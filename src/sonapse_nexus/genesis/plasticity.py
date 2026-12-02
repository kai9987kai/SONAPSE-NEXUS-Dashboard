"""NEXUS-GENESIS: Function-preserving neurogenesis, synapse addition, and importance pruning."""

from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn

from sonapse_nexus.core.connectome import AdaptiveConnectome, NeuronRecord


def expand_neurons_function_preserving(
    model: AdaptiveConnectome,
    num_new: int = 8,
    step: int = 0,
    max_neurons: int = 96,
    seed: int = 101,
) -> int:
    """Adds neurons with zero outgoing weights so f_post(x) == f_pre(x) exactly at birth."""
    allowed = max(0, min(int(num_new), int(max_neurons) - model.hidden_dim))
    if allowed <= 0:
        return 0

    old_h = model.hidden_dim
    new_h = old_h + allowed
    gen = torch.Generator().manual_seed(int(seed + step + old_h))
    dev = model.W_rec.device
    dt = model.W_rec.dtype

    with torch.no_grad():
        # 1. Expand W_rec (new_h x new_h):
        # Incoming to newborn rows (old_h:new_h, :old_h) get small random weights so newborn neurons activate;
        # Outgoing from newborn cols (:old_h, old_h:new_h) are STRICTLY ZERO so existing neurons see zero delta!
        new_W = torch.zeros(new_h, new_h, device=dev, dtype=dt)
        new_W[:old_h, :old_h] = model.W_rec.data
        new_W[old_h:, :old_h] = torch.randn(allowed, old_h, generator=gen, dtype=dt).to(dev) * (0.35 / np.sqrt(old_h))
        new_W[old_h:, old_h:] = torch.eye(allowed, device=dev, dtype=dt) * 0.15

        # 2. Expand U_in (new_h x input_dim): small non-zero sensory projections for newborn neurons
        new_U = torch.zeros(new_h, model.input_dim, device=dev, dtype=dt)
        new_U[:old_h, :] = model.U_in.data
        new_U[old_h:, :] = torch.randn(allowed, model.input_dim, generator=gen, dtype=dt).to(dev) * (
            0.8 / np.sqrt(model.input_dim)
        )

        new_b = torch.zeros(new_h, device=dev, dtype=dt)
        new_b[:old_h] = model.b_rec.data

        # 3. Expand V_out (output_dim x new_h): columns for newborn neurons are STRICTLY ZERO -> exact output preservation!
        new_V = torch.zeros(model.output_dim, new_h, device=dev, dtype=dt)
        new_V[:, :old_h] = model.V_out.data

        model.W_rec = nn.Parameter(new_W)
        model.U_in = nn.Parameter(new_U)
        model.b_rec = nn.Parameter(new_b)
        model.V_out = nn.Parameter(new_V)

        # Expand auxiliary gate & distal layers cleanly
        old_gate_w, old_gate_b = model.gate_in.weight.data, model.gate_in.bias.data
        model.gate_in = nn.Linear(model.input_dim, new_h).to(dev)
        model.gate_in.weight.data[:old_h] = old_gate_w
        model.gate_in.bias.data[:old_h] = old_gate_b

        old_dist_w, old_dist_b = model.distal_in.weight.data, model.distal_in.bias.data
        model.distal_in = nn.Linear(model.input_dim, new_h).to(dev)
        model.distal_in.weight.data[:old_h] = old_dist_w
        model.distal_in.bias.data[:old_h] = old_dist_b

        # Expand structural & plasticity buffers
        new_adj = torch.ones(new_h, new_h, device=dev, dtype=dt)
        new_adj[:old_h, :old_h] = model.adj_mask
        model.register_buffer("adj_mask", new_adj)

        new_gain = torch.ones(new_h, device=dev, dtype=dt)
        new_gain[:old_h] = model.neuron_gain
        model.register_buffer("neuron_gain", new_gain)

        for name, old_buf, shape, fill in (
            ("lock_W", model.lock_W, (new_h, new_h), False),
            ("lock_U", model.lock_U, (new_h, model.input_dim), False),
            ("lock_V", model.lock_V, (model.output_dim, new_h), False),
            ("imp_W", model.imp_W, (new_h, new_h), 0.0),
            ("imp_U", model.imp_U, (new_h, model.input_dim), 0.0),
            ("imp_V", model.imp_V, (model.output_dim, new_h), 0.0),
            ("ewc_omega_W", model.ewc_omega_W, (new_h, new_h), 0.0),
            ("ewc_omega_U", model.ewc_omega_U, (new_h, model.input_dim), 0.0),
            ("ewc_omega_V", model.ewc_omega_V, (model.output_dim, new_h), 0.0),
            ("ewc_anchor_W", model.ewc_anchor_W, (new_h, new_h), 0.0),
            ("ewc_anchor_U", model.ewc_anchor_U, (new_h, model.input_dim), 0.0),
            ("ewc_anchor_V", model.ewc_anchor_V, (model.output_dim, new_h), 0.0),
        ):
            b_dt = torch.bool if isinstance(fill, bool) else dt
            nb = torch.full(shape, fill, device=dev, dtype=b_dt)
            nb[: old_buf.shape[0], : old_buf.shape[1]] = old_buf
            model.register_buffer(name, nb)

    model.hidden_dim = new_h
    model.persistent_state = None
    model.metadata.hidden_dim = new_h
    for k in range(allowed):
        serial = model.metadata.next_node_serial
        model.metadata.next_node_serial += 1
        idx = old_h + k
        model.metadata.neurons.append(
            NeuronRecord(
                node_id=f"node_{serial:04d}",
                index=idx,
                region_id=f"reg_{idx % model.num_regions}",
                born_step=step,
                origin="genesis_function_preserving",
            )
        )
    model.metadata.developmental_history.append(
        {"step": step, "event": "expand_neurons_function_preserving", "added": allowed, "new_hidden_dim": new_h}
    )
    return allowed


def add_zero_init_connections(model: AdaptiveConnectome, fraction: float = 0.15, step: int = 0, seed: int = 55) -> int:
    """Activates previously absent synapses with zero initial weight (exact function preservation)."""
    rng = np.random.default_rng(int(seed + step))
    with torch.no_grad():
        absent = (model.adj_mask < 0.5).nonzero(as_tuple=False)
        if len(absent) == 0:
            return 0
        k = max(1, min(len(absent), int(round(fraction * len(absent)))))
        chosen_idx = rng.choice(len(absent), size=k, replace=False)
        chosen = absent[chosen_idx]
        model.adj_mask[chosen[:, 0], chosen[:, 1]] = 1.0
        model.W_rec.data[chosen[:, 0], chosen[:, 1]] = 0.0
    model.metadata.developmental_history.append({"step": step, "event": "add_zero_init_connections", "added": int(k)})
    return int(k)


def prune_unimportant_connections(
    model: AdaptiveConnectome, fraction: float = 0.15, step: int = 0, min_density: float = 0.25
) -> int:
    """Prunes lowest-importance unlocked off-diagonal synapses while respecting minimum density."""
    with torch.no_grad():
        h = model.hidden_dim
        diag = torch.eye(h, dtype=torch.bool, device=model.adj_mask.device)
        eligible = (model.adj_mask > 0.5) & (~model.lock_W) & (~diag)
        cand_idx = eligible.nonzero(as_tuple=False)
        min_edges = int(np.ceil(min_density * h * h))
        removable = max(0, model.active_synapse_count() - min_edges)
        k = min(len(cand_idx), removable, max(0, int(round(fraction * len(cand_idx)))))
        if k <= 0:
            return 0
        scores = (model.imp_W + 0.05 * model.W_rec.abs())[eligible]
        lowest = torch.topk(scores, k=k, largest=False).indices
        to_prune = cand_idx[lowest]
        model.adj_mask[to_prune[:, 0], to_prune[:, 1]] = 0.0
        model.W_rec.data[to_prune[:, 0], to_prune[:, 1]] = 0.0
    model.metadata.developmental_history.append({"step": step, "event": "prune_connections", "pruned": int(k)})
    return int(k)
