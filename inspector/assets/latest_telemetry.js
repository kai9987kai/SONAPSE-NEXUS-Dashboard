window.SONAPSE_NEXUS_TELEMETRY = {
  "arm": "evidence_guided",
  "mode": "evidence_guided",
  "seed": 42,
  "metrics": {
    "final_composite_accuracy": 0.50889,
    "pre_damage_mean_accuracy": 0.49185,
    "damaged_mean_accuracy": 0.22296,
    "final_task2_accuracy": 0.53556,
    "old_task_retention_ratio": 0.57179,
    "backward_transfer": -0.37111,
    "forgetting": 0.37111,
    "relative_recovery_task2": 1.29605,
    "relative_recovery_all": 1.06336,
    "recovery_steps_to_80pct": 9,
    "transactions_attempted": 5,
    "transactions_committed": 3,
    "transactions_rejected": 2,
    "intervention_acceptance_rate": 0.6,
    "wasted_adaptation_steps": 28,
    "final_parameter_count": 7156,
    "memory_floats_used": 1280
  },
  "sealed_task_accuracies": {
    "0": 0.18667,
    "1": 0.80444,
    "2": 0.53556
  },
  "resources": {
    "elapsed_seconds": 16.4957,
    "peak_rss_mb": 448.05,
    "free_disk_gb": 18.671,
    "min_observed_free_disk_gb": 18.671,
    "training_steps": 108,
    "adaptation_steps": 74,
    "simulation_rollout_steps": 0,
    "pretrained_donor_steps": 70,
    "total_accounted_steps_with_donors": 252,
    "environment_interactions": 3456,
    "limits": {
      "min_free_disk_gb": 15.0,
      "max_ram_mb": 2560.0,
      "max_parameters": 32768,
      "max_memory_floats": 1280,
      "max_adaptation_steps": 84,
      "max_wall_seconds": 1800.0
    },
    "sealed_eval_access_count": 0
  },
  "transactions": [
    {
      "transaction_id": "tx_0030_abb024e8",
      "step": 30,
      "diagnostic_trigger": "common_mode_failure",
      "action": "graft_verified_specialist",
      "mechanism": "tether_ii_cross_channel_fallback",
      "supporting_experiment_ids": [
        "c3_t1_damage_two_soft",
        "c3_t1_damage_two_correlated",
        "c4_tether_vs_iit_worst_recoverable",
        "c5_tether2_tether_fallback_damage_common_s701"
      ],
      "predicted_utility": 0.9702,
      "predicted_perf_delta": 0.26956,
      "predicted_uncertainty": 0.31711,
      "estimated_cost": 0.12,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.31559,
        "candidate_composite_score": 0.54298,
        "score_delta": 0.22739,
        "reference_current_acc": 0.16927,
        "candidate_current_acc": 0.89978,
        "reference_old_acc": 0.49443,
        "candidate_old_acc": 0.1069,
        "is_numerically_stable": true,
        "within_resource_limits": true,
        "adaptation_steps_spent": 16,
        "accepted": true,
        "rejection_reason": null
      },
      "committed": true,
      "rolled_back": false,
      "error_message": null
    },
    {
      "transaction_id": "tx_0045_de01ef17",
      "step": 45,
      "diagnostic_trigger": "catastrophic_forgetting",
      "action": "activate_memory_replay",
      "mechanism": "constrained_experience_replay",
      "supporting_experiment_ids": [
        "c2_iib_dense_replay_vs_dense",
        "c4_digits_split_lam0_lock0_rep0.25",
        "c4_digits_split_lam0_lock0_rep0.5",
        "c4_digits_permuted_lam0_lock0_rep0.1",
        "c4_digits_permuted_lam0_lock0_rep0.25",
        "c4_digits_permuted_lam0_lock0_rep0.5"
      ],
      "predicted_utility": 0.1847,
      "predicted_perf_delta": 0.13581,
      "predicted_uncertainty": 0.13567,
      "estimated_cost": 0.1,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.53764,
        "candidate_composite_score": 0.52851,
        "score_delta": -0.00913,
        "reference_current_acc": 0.88641,
        "candidate_current_acc": 0.87528,
        "reference_old_acc": 0.11136,
        "candidate_old_acc": 0.10468,
        "is_numerically_stable": true,
        "within_resource_limits": true,
        "adaptation_steps_spent": 14,
        "accepted": false,
        "rejection_reason": "insufficient_validation_gain(delta=-0.0091 < 0.0020)"
      },
      "committed": false,
      "rolled_back": true,
      "error_message": null
    },
    {
      "transaction_id": "tx_0060_c6f0a6db",
      "step": 60,
      "diagnostic_trigger": "unstable_recurrent_dynamics",
      "action": "activate_memory_replay",
      "mechanism": "constrained_experience_replay",
      "supporting_experiment_ids": [
        "c2_iib_dense_replay_vs_dense",
        "c4_digits_split_lam0_lock0_rep0.25",
        "c4_digits_split_lam0_lock0_rep0.5",
        "c4_digits_permuted_lam0_lock0_rep0.1",
        "c4_digits_permuted_lam0_lock0_rep0.25",
        "c4_digits_permuted_lam0_lock0_rep0.5"
      ],
      "predicted_utility": 0.15662,
      "predicted_perf_delta": 0.13581,
      "predicted_uncertainty": 0.22927,
      "estimated_cost": 0.1,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.29616,
        "candidate_composite_score": 0.3701,
        "score_delta": 0.07394,
        "reference_current_acc": 0.1804,
        "candidate_current_acc": 0.31849,
        "reference_old_acc": 0.43764,
        "candidate_old_acc": 0.43318,
        "is_numerically_stable": false,
        "within_resource_limits": true,
        "adaptation_steps_spent": 14,
        "accepted": false,
        "rejection_reason": "numerical_or_spectral_instability(spec=2.416)"
      },
      "committed": false,
      "rolled_back": true,
      "error_message": null
    },
    {
      "transaction_id": "tx_0075_9a428bcc",
      "step": 75,
      "diagnostic_trigger": "unstable_recurrent_dynamics",
      "action": "activate_memory_replay",
      "mechanism": "constrained_experience_replay",
      "supporting_experiment_ids": [
        "c2_iib_dense_replay_vs_dense",
        "c4_digits_split_lam0_lock0_rep0.25",
        "c4_digits_split_lam0_lock0_rep0.5",
        "c4_digits_permuted_lam0_lock0_rep0.1",
        "c4_digits_permuted_lam0_lock0_rep0.25",
        "c4_digits_permuted_lam0_lock0_rep0.5"
      ],
      "predicted_utility": 0.14421,
      "predicted_perf_delta": 0.11345,
      "predicted_uncertainty": 0.12819,
      "estimated_cost": 0.1,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.4221,
        "candidate_composite_score": 0.58925,
        "score_delta": 0.16715,
        "reference_current_acc": 0.42762,
        "candidate_current_acc": 0.66592,
        "reference_old_acc": 0.41537,
        "candidate_old_acc": 0.49555,
        "is_numerically_stable": true,
        "within_resource_limits": true,
        "adaptation_steps_spent": 14,
        "accepted": true,
        "rejection_reason": null
      },
      "committed": true,
      "rolled_back": false,
      "error_message": null
    },
    {
      "transaction_id": "tx_0079_f7af9045",
      "step": 79,
      "diagnostic_trigger": "common_mode_failure",
      "action": "graft_verified_specialist",
      "mechanism": "tether_ii_cross_channel_fallback",
      "supporting_experiment_ids": [
        "c3_t1_damage_two_soft",
        "c3_t1_damage_two_correlated",
        "c4_tether_vs_iit_worst_recoverable",
        "c5_tether2_tether_fallback_damage_common_s701"
      ],
      "predicted_utility": 0.54279,
      "predicted_perf_delta": 0.23401,
      "predicted_uncertainty": 0.22449,
      "estimated_cost": 0.12,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.18792,
        "candidate_composite_score": 0.27439,
        "score_delta": 0.08647,
        "reference_current_acc": 0.10022,
        "candidate_current_acc": 0.13808,
        "reference_old_acc": 0.2951,
        "candidate_old_acc": 0.44098,
        "is_numerically_stable": true,
        "within_resource_limits": true,
        "adaptation_steps_spent": 16,
        "accepted": true,
        "rejection_reason": null
      },
      "committed": true,
      "rolled_back": false,
      "error_message": null
    }
  ],
  "diagnostics": [
    {
      "step": 15,
      "primary_failure": "healthy",
      "secondary_failures": [],
      "confidence": 0.8,
      "severity": 0.0,
      "metrics": {
        "current_val_acc": 0.81069,
        "old_task_retention": 1.0,
        "forgetting_gap": 0.0,
        "damage_drop": 0.0,
        "disagreement": 0.15145,
        "spectral_radius": 1.66204,
        "effective_rank_ratio": 0.14561
      },
      "causal_attributions": {
        "reg_0": 0.35247,
        "reg_1": 0.35426,
        "reg_2": 0.18024
      },
      "recommended_actions": [
        "no_op"
      ]
    },
    {
      "step": 30,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.16927,
        "old_task_retention": 0.60989,
        "forgetting_gap": 0.31626,
        "damage_drop": 0.0,
        "disagreement": 0.81737,
        "spectral_radius": 1.78951,
        "effective_rank_ratio": 0.16581
      },
      "causal_attributions": {
        "reg_0": -1.10247,
        "reg_1": -1.00733,
        "reg_2": -1.11074
      },
      "recommended_actions": [
        "graft_verified_specialist"
      ]
    },
    {
      "step": 45,
      "primary_failure": "catastrophic_forgetting",
      "secondary_failures": [],
      "confidence": 0.95,
      "severity": 0.6993,
      "metrics": {
        "current_val_acc": 0.88641,
        "old_task_retention": 0.13736,
        "forgetting_gap": 0.69933,
        "damage_drop": 0.0,
        "disagreement": 0.21826,
        "spectral_radius": 2.01525,
        "effective_rank_ratio": 0.13885
      },
      "causal_attributions": {
        "reg_0": 0.00197,
        "reg_1": -0.00961,
        "reg_2": -0.00798
      },
      "recommended_actions": [
        "activate_memory_replay",
        "freeze_important_subgraph"
      ]
    },
    {
      "step": 60,
      "primary_failure": "unstable_recurrent_dynamics",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.95,
      "severity": 0.95,
      "metrics": {
        "current_val_acc": 0.1804,
        "old_task_retention": 0.50052,
        "forgetting_gap": 0.41091,
        "damage_drop": 0.0,
        "disagreement": 0.81292,
        "spectral_radius": 2.20876,
        "effective_rank_ratio": 0.10376
      },
      "causal_attributions": {
        "reg_0": 0.08951,
        "reg_1": 0.08274,
        "reg_2": 0.05993
      },
      "recommended_actions": [
        "stabilise_dynamics_and_lr",
        "restore_checkpoint"
      ]
    },
    {
      "step": 75,
      "primary_failure": "unstable_recurrent_dynamics",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.95,
      "severity": 0.95,
      "metrics": {
        "current_val_acc": 0.42762,
        "old_task_retention": 0.47505,
        "forgetting_gap": 0.43318,
        "damage_drop": 0.0,
        "disagreement": 0.74388,
        "spectral_radius": 2.22252,
        "effective_rank_ratio": 0.05899
      },
      "causal_attributions": {
        "reg_0": -0.08113,
        "reg_1": -0.02109,
        "reg_2": -0.07793
      },
      "recommended_actions": [
        "stabilise_dynamics_and_lr",
        "restore_checkpoint"
      ]
    },
    {
      "step": 79,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.10022,
        "old_task_retention": 0.34007,
        "forgetting_gap": 0.55345,
        "damage_drop": 0.36526,
        "disagreement": 0.90646,
        "spectral_radius": 2.10274,
        "effective_rank_ratio": 0.1081
      },
      "causal_attributions": {
        "reg_0": 0.0,
        "reg_1": 0.0,
        "reg_2": 0.0
      },
      "recommended_actions": [
        "graft_verified_specialist"
      ]
    },
    {
      "step": 90,
      "primary_failure": "unstable_recurrent_dynamics",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.95,
      "severity": 0.95,
      "metrics": {
        "current_val_acc": 0.31403,
        "old_task_retention": 0.52149,
        "forgetting_gap": 0.39087,
        "damage_drop": 0.15145,
        "disagreement": 0.98998,
        "spectral_radius": 2.42243,
        "effective_rank_ratio": 0.03309
      },
      "causal_attributions": {
        "reg_0": -0.04309,
        "reg_1": 0.06683,
        "reg_2": 0.03279
      },
      "recommended_actions": [
        "stabilise_dynamics_and_lr",
        "restore_checkpoint"
      ]
    },
    {
      "step": 102,
      "primary_failure": "unstable_recurrent_dynamics",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.95,
      "severity": 0.95,
      "metrics": {
        "current_val_acc": 0.50557,
        "old_task_retention": 0.54775,
        "forgetting_gap": 0.37082,
        "damage_drop": 0.0,
        "disagreement": 0.48775,
        "spectral_radius": 2.54514,
        "effective_rank_ratio": 0.05364
      },
      "causal_attributions": {
        "reg_0": -0.01218,
        "reg_1": 0.09558,
        "reg_2": 0.01271
      },
      "recommended_actions": [
        "stabilise_dynamics_and_lr",
        "restore_checkpoint"
      ]
    }
  ],
  "topology": {
    "hidden_dim": 32,
    "num_regions": 3,
    "dynamics_type": "standard_leaky",
    "dual_soma_enabled": false,
    "parameter_count": 7156,
    "active_synapses": 765,
    "locked_fraction": 0.0,
    "graft_ids": [
      "graft_tether_0",
      "graft_tether_1"
    ],
    "neurons": [
      {
        "node_id": "node_0000",
        "index": 0,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0001",
        "index": 1,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0002",
        "index": 2,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0003",
        "index": 3,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0004",
        "index": 4,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0005",
        "index": 5,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0006",
        "index": 6,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0007",
        "index": 7,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0008",
        "index": 8,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0009",
        "index": 9,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0010",
        "index": 10,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0011",
        "index": 11,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0012",
        "index": 12,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0013",
        "index": 13,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0014",
        "index": 14,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0015",
        "index": 15,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0016",
        "index": 16,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0017",
        "index": 17,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0018",
        "index": 18,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0019",
        "index": 19,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0020",
        "index": 20,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0021",
        "index": 21,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0022",
        "index": 22,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0023",
        "index": 23,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0024",
        "index": 24,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0025",
        "index": 25,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0026",
        "index": 26,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0027",
        "index": 27,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0028",
        "index": 28,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0029",
        "index": 29,
        "region_id": "reg_2",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0030",
        "index": 30,
        "region_id": "reg_0",
        "born_step": 0,
        "origin": "founder",
        "active": true
      },
      {
        "node_id": "node_0031",
        "index": 31,
        "region_id": "reg_1",
        "born_step": 0,
        "origin": "founder",
        "active": true
      }
    ],
    "regions": [
      {
        "region_id": "reg_0",
        "role": "sensory",
        "gain": 1.0,
        "inhibited": false
      },
      {
        "region_id": "reg_1",
        "role": "association",
        "gain": 1.0,
        "inhibited": false
      },
      {
        "region_id": "reg_2",
        "role": "motor",
        "gain": 1.0,
        "inhibited": false
      }
    ],
    "edges_sample": [
      {
        "src": 0,
        "dst": 0,
        "weight": 0.5844,
        "locked": false
      },
      {
        "src": 0,
        "dst": 1,
        "weight": -0.3114,
        "locked": false
      },
      {
        "src": 0,
        "dst": 2,
        "weight": -0.2177,
        "locked": false
      },
      {
        "src": 0,
        "dst": 3,
        "weight": -0.8273,
        "locked": false
      },
      {
        "src": 0,
        "dst": 4,
        "weight": 0.0679,
        "locked": false
      },
      {
        "src": 0,
        "dst": 5,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 7,
        "weight": 0.2577,
        "locked": false
      },
      {
        "src": 0,
        "dst": 8,
        "weight": 0.0681,
        "locked": false
      },
      {
        "src": 0,
        "dst": 10,
        "weight": -0.0938,
        "locked": false
      },
      {
        "src": 0,
        "dst": 12,
        "weight": -0.187,
        "locked": false
      },
      {
        "src": 0,
        "dst": 13,
        "weight": 0.2026,
        "locked": false
      },
      {
        "src": 0,
        "dst": 14,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 15,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 16,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 19,
        "weight": -0.8215,
        "locked": false
      },
      {
        "src": 0,
        "dst": 22,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 23,
        "weight": 0.3135,
        "locked": false
      },
      {
        "src": 0,
        "dst": 24,
        "weight": -0.0098,
        "locked": false
      },
      {
        "src": 0,
        "dst": 25,
        "weight": 0.2938,
        "locked": false
      },
      {
        "src": 0,
        "dst": 26,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 27,
        "weight": 0.1755,
        "locked": false
      },
      {
        "src": 0,
        "dst": 28,
        "weight": -0.1566,
        "locked": false
      },
      {
        "src": 0,
        "dst": 29,
        "weight": 0.6654,
        "locked": false
      },
      {
        "src": 0,
        "dst": 30,
        "weight": -0.1098,
        "locked": false
      },
      {
        "src": 0,
        "dst": 31,
        "weight": -0.1232,
        "locked": false
      },
      {
        "src": 1,
        "dst": 0,
        "weight": 0.238,
        "locked": false
      },
      {
        "src": 1,
        "dst": 1,
        "weight": 0.699,
        "locked": false
      },
      {
        "src": 1,
        "dst": 2,
        "weight": 0.5934,
        "locked": false
      },
      {
        "src": 1,
        "dst": 4,
        "weight": 0.3293,
        "locked": false
      },
      {
        "src": 1,
        "dst": 6,
        "weight": 0.3717,
        "locked": false
      },
      {
        "src": 1,
        "dst": 8,
        "weight": -0.4879,
        "locked": false
      },
      {
        "src": 1,
        "dst": 9,
        "weight": 0.1923,
        "locked": false
      },
      {
        "src": 1,
        "dst": 10,
        "weight": -0.2039,
        "locked": false
      },
      {
        "src": 1,
        "dst": 12,
        "weight": 0.0779,
        "locked": false
      },
      {
        "src": 1,
        "dst": 15,
        "weight": -0.7395,
        "locked": false
      },
      {
        "src": 1,
        "dst": 16,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 19,
        "weight": 0.1254,
        "locked": false
      },
      {
        "src": 1,
        "dst": 20,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 21,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 22,
        "weight": 0.2413,
        "locked": false
      },
      {
        "src": 1,
        "dst": 23,
        "weight": -0.0144,
        "locked": false
      },
      {
        "src": 1,
        "dst": 26,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 28,
        "weight": 0.0332,
        "locked": false
      },
      {
        "src": 1,
        "dst": 31,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 0,
        "weight": -0.0399,
        "locked": false
      },
      {
        "src": 2,
        "dst": 1,
        "weight": 0.0744,
        "locked": false
      },
      {
        "src": 2,
        "dst": 2,
        "weight": 0.4646,
        "locked": false
      },
      {
        "src": 2,
        "dst": 3,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 4,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 5,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 7,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 8,
        "weight": -1.054,
        "locked": false
      },
      {
        "src": 2,
        "dst": 11,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 12,
        "weight": -0.3101,
        "locked": false
      },
      {
        "src": 2,
        "dst": 13,
        "weight": -0.0388,
        "locked": false
      },
      {
        "src": 2,
        "dst": 14,
        "weight": -0.0045,
        "locked": false
      },
      {
        "src": 2,
        "dst": 15,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 17,
        "weight": -1.0398,
        "locked": false
      },
      {
        "src": 2,
        "dst": 18,
        "weight": 0.7093,
        "locked": false
      },
      {
        "src": 2,
        "dst": 19,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 21,
        "weight": 0.3539,
        "locked": false
      },
      {
        "src": 2,
        "dst": 23,
        "weight": 0.2554,
        "locked": false
      },
      {
        "src": 2,
        "dst": 24,
        "weight": -0.2421,
        "locked": false
      },
      {
        "src": 2,
        "dst": 25,
        "weight": -0.0467,
        "locked": false
      },
      {
        "src": 2,
        "dst": 26,
        "weight": 0.1695,
        "locked": false
      },
      {
        "src": 2,
        "dst": 28,
        "weight": -0.155,
        "locked": false
      },
      {
        "src": 2,
        "dst": 29,
        "weight": -0.5048,
        "locked": false
      },
      {
        "src": 2,
        "dst": 30,
        "weight": -0.5445,
        "locked": false
      },
      {
        "src": 2,
        "dst": 31,
        "weight": -0.1515,
        "locked": false
      },
      {
        "src": 3,
        "dst": 0,
        "weight": -0.958,
        "locked": false
      },
      {
        "src": 3,
        "dst": 1,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 3,
        "weight": 0.5766,
        "locked": false
      },
      {
        "src": 3,
        "dst": 4,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 5,
        "weight": -0.4836,
        "locked": false
      },
      {
        "src": 3,
        "dst": 6,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 8,
        "weight": -0.0544,
        "locked": false
      },
      {
        "src": 3,
        "dst": 9,
        "weight": -0.5117,
        "locked": false
      },
      {
        "src": 3,
        "dst": 11,
        "weight": -0.4228,
        "locked": false
      },
      {
        "src": 3,
        "dst": 13,
        "weight": 0.0629,
        "locked": false
      },
      {
        "src": 3,
        "dst": 15,
        "weight": 0.0579,
        "locked": false
      },
      {
        "src": 3,
        "dst": 17,
        "weight": -0.4839,
        "locked": false
      },
      {
        "src": 3,
        "dst": 18,
        "weight": 0.4655,
        "locked": false
      },
      {
        "src": 3,
        "dst": 20,
        "weight": -0.052,
        "locked": false
      },
      {
        "src": 3,
        "dst": 21,
        "weight": -0.0687,
        "locked": false
      },
      {
        "src": 3,
        "dst": 23,
        "weight": -0.1107,
        "locked": false
      },
      {
        "src": 3,
        "dst": 24,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 25,
        "weight": -0.1925,
        "locked": false
      },
      {
        "src": 3,
        "dst": 26,
        "weight": 0.5593,
        "locked": false
      },
      {
        "src": 3,
        "dst": 30,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 31,
        "weight": 0.3494,
        "locked": false
      },
      {
        "src": 4,
        "dst": 0,
        "weight": 0.3453,
        "locked": false
      },
      {
        "src": 4,
        "dst": 1,
        "weight": 0.2471,
        "locked": false
      },
      {
        "src": 4,
        "dst": 4,
        "weight": 0.058,
        "locked": false
      },
      {
        "src": 4,
        "dst": 6,
        "weight": -0.3373,
        "locked": false
      },
      {
        "src": 4,
        "dst": 7,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 4,
        "dst": 8,
        "weight": -0.6575,
        "locked": false
      },
      {
        "src": 4,
        "dst": 9,
        "weight": -0.0426,
        "locked": false
      },
      {
        "src": 4,
        "dst": 11,
        "weight": 0.0793,
        "locked": false
      },
      {
        "src": 4,
        "dst": 12,
        "weight": -0.0061,
        "locked": false
      },
      {
        "src": 4,
        "dst": 13,
        "weight": -0.9793,
        "locked": false
      },
      {
        "src": 4,
        "dst": 14,
        "weight": -0.0301,
        "locked": false
      },
      {
        "src": 4,
        "dst": 15,
        "weight": -0.3437,
        "locked": false
      },
      {
        "src": 4,
        "dst": 18,
        "weight": -0.7845,
        "locked": false
      },
      {
        "src": 4,
        "dst": 20,
        "weight": 0.7543,
        "locked": false
      },
      {
        "src": 4,
        "dst": 21,
        "weight": 0.8876,
        "locked": false
      },
      {
        "src": 4,
        "dst": 22,
        "weight": 0.0186,
        "locked": false
      },
      {
        "src": 4,
        "dst": 23,
        "weight": -0.4805,
        "locked": false
      },
      {
        "src": 4,
        "dst": 24,
        "weight": -0.4683,
        "locked": false
      },
      {
        "src": 4,
        "dst": 26,
        "weight": -0.1502,
        "locked": false
      },
      {
        "src": 4,
        "dst": 28,
        "weight": -0.4868,
        "locked": false
      },
      {
        "src": 4,
        "dst": 29,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 4,
        "dst": 30,
        "weight": -0.1092,
        "locked": false
      },
      {
        "src": 4,
        "dst": 31,
        "weight": 0.2439,
        "locked": false
      },
      {
        "src": 5,
        "dst": 3,
        "weight": -0.0666,
        "locked": false
      },
      {
        "src": 5,
        "dst": 5,
        "weight": 0.3193,
        "locked": false
      },
      {
        "src": 5,
        "dst": 6,
        "weight": -0.5642,
        "locked": false
      },
      {
        "src": 5,
        "dst": 8,
        "weight": -0.2229,
        "locked": false
      },
      {
        "src": 5,
        "dst": 9,
        "weight": 0.1872,
        "locked": false
      },
      {
        "src": 5,
        "dst": 10,
        "weight": -0.4277,
        "locked": false
      },
      {
        "src": 5,
        "dst": 11,
        "weight": 0.3882,
        "locked": false
      },
      {
        "src": 5,
        "dst": 15,
        "weight": 0.1801,
        "locked": false
      },
      {
        "src": 5,
        "dst": 16,
        "weight": -0.303,
        "locked": false
      },
      {
        "src": 5,
        "dst": 17,
        "weight": 0.2084,
        "locked": false
      },
      {
        "src": 5,
        "dst": 20,
        "weight": 0.4981,
        "locked": false
      },
      {
        "src": 5,
        "dst": 23,
        "weight": 0.0499,
        "locked": false
      },
      {
        "src": 5,
        "dst": 25,
        "weight": -0.1318,
        "locked": false
      },
      {
        "src": 5,
        "dst": 26,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 5,
        "dst": 27,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 5,
        "dst": 28,
        "weight": -0.4202,
        "locked": false
      },
      {
        "src": 5,
        "dst": 30,
        "weight": -0.0828,
        "locked": false
      },
      {
        "src": 5,
        "dst": 31,
        "weight": -0.205,
        "locked": false
      },
      {
        "src": 6,
        "dst": 1,
        "weight": -0.1012,
        "locked": false
      },
      {
        "src": 6,
        "dst": 4,
        "weight": 0.2963,
        "locked": false
      },
      {
        "src": 6,
        "dst": 5,
        "weight": -0.231,
        "locked": false
      },
      {
        "src": 6,
        "dst": 6,
        "weight": 0.3305,
        "locked": false
      },
      {
        "src": 6,
        "dst": 8,
        "weight": 0.0424,
        "locked": false
      },
      {
        "src": 6,
        "dst": 9,
        "weight": -0.3276,
        "locked": false
      },
      {
        "src": 6,
        "dst": 10,
        "weight": 0.6376,
        "locked": false
      },
      {
        "src": 6,
        "dst": 11,
        "weight": -0.3832,
        "locked": false
      },
      {
        "src": 6,
        "dst": 13,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 16,
        "weight": 0.0813,
        "locked": false
      },
      {
        "src": 6,
        "dst": 18,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 20,
        "weight": -0.4204,
        "locked": false
      },
      {
        "src": 6,
        "dst": 21,
        "weight": 0.1115,
        "locked": false
      },
      {
        "src": 6,
        "dst": 22,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 23,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 24,
        "weight": -0.3559,
        "locked": false
      },
      {
        "src": 6,
        "dst": 25,
        "weight": 0.2903,
        "locked": false
      },
      {
        "src": 6,
        "dst": 26,
        "weight": -0.1576,
        "locked": false
      },
      {
        "src": 6,
        "dst": 28,
        "weight": 0.1529,
        "locked": false
      },
      {
        "src": 6,
        "dst": 29,
        "weight": -0.7495,
        "locked": false
      },
      {
        "src": 6,
        "dst": 30,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 31,
        "weight": 0.0942,
        "locked": false
      },
      {
        "src": 7,
        "dst": 0,
        "weight": -0.3936,
        "locked": false
      },
      {
        "src": 7,
        "dst": 1,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 3,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 5,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 7,
        "weight": 0.4888,
        "locked": false
      },
      {
        "src": 7,
        "dst": 8,
        "weight": 0.7115,
        "locked": false
      },
      {
        "src": 7,
        "dst": 9,
        "weight": 0.0152,
        "locked": false
      },
      {
        "src": 7,
        "dst": 10,
        "weight": 0.1548,
        "locked": false
      },
      {
        "src": 7,
        "dst": 13,
        "weight": -0.3924,
        "locked": false
      },
      {
        "src": 7,
        "dst": 14,
        "weight": 0.2857,
        "locked": false
      },
      {
        "src": 7,
        "dst": 16,
        "weight": -0.8763,
        "locked": false
      },
      {
        "src": 7,
        "dst": 17,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 18,
        "weight": -0.048,
        "locked": false
      },
      {
        "src": 7,
        "dst": 19,
        "weight": 0.4437,
        "locked": false
      },
      {
        "src": 7,
        "dst": 20,
        "weight": 0.2141,
        "locked": false
      },
      {
        "src": 7,
        "dst": 21,
        "weight": -0.5782,
        "locked": false
      },
      {
        "src": 7,
        "dst": 22,
        "weight": 0.0733,
        "locked": false
      },
      {
        "src": 7,
        "dst": 23,
        "weight": -0.33,
        "locked": false
      },
      {
        "src": 7,
        "dst": 24,
        "weight": 0.1126,
        "locked": false
      },
      {
        "src": 7,
        "dst": 25,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 27,
        "weight": -0.0853,
        "locked": false
      },
      {
        "src": 7,
        "dst": 28,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 29,
        "weight": -0.7668,
        "locked": false
      },
      {
        "src": 7,
        "dst": 30,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 31,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 0,
        "weight": -0.2347,
        "locked": false
      },
      {
        "src": 8,
        "dst": 1,
        "weight": -0.2314,
        "locked": false
      },
      {
        "src": 8,
        "dst": 2,
        "weight": 0.0792,
        "locked": false
      },
      {
        "src": 8,
        "dst": 3,
        "weight": 0.0897,
        "locked": false
      },
      {
        "src": 8,
        "dst": 4,
        "weight": -0.0671,
        "locked": false
      },
      {
        "src": 8,
        "dst": 5,
        "weight": -0.4997,
        "locked": false
      },
      {
        "src": 8,
        "dst": 6,
        "weight": 0.1005,
        "locked": false
      },
      {
        "src": 8,
        "dst": 7,
        "weight": 0.0792,
        "locked": false
      },
      {
        "src": 8,
        "dst": 8,
        "weight": -0.7682,
        "locked": false
      },
      {
        "src": 8,
        "dst": 10,
        "weight": -0.0757,
        "locked": false
      },
      {
        "src": 8,
        "dst": 11,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 12,
        "weight": 0.2923,
        "locked": false
      },
      {
        "src": 8,
        "dst": 15,
        "weight": 0.1517,
        "locked": false
      },
      {
        "src": 8,
        "dst": 17,
        "weight": -0.328,
        "locked": false
      },
      {
        "src": 8,
        "dst": 18,
        "weight": 0.318,
        "locked": false
      },
      {
        "src": 8,
        "dst": 19,
        "weight": 0.2845,
        "locked": false
      },
      {
        "src": 8,
        "dst": 20,
        "weight": -0.3165,
        "locked": false
      },
      {
        "src": 8,
        "dst": 21,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 24,
        "weight": 0.0207,
        "locked": false
      },
      {
        "src": 8,
        "dst": 26,
        "weight": 0.0625,
        "locked": false
      },
      {
        "src": 8,
        "dst": 27,
        "weight": -0.0004,
        "locked": false
      },
      {
        "src": 8,
        "dst": 28,
        "weight": 0.1609,
        "locked": false
      },
      {
        "src": 8,
        "dst": 30,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 31,
        "weight": 0.4256,
        "locked": false
      },
      {
        "src": 9,
        "dst": 0,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 1,
        "weight": 0.3488,
        "locked": false
      },
      {
        "src": 9,
        "dst": 2,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 3,
        "weight": -0.35,
        "locked": false
      },
      {
        "src": 9,
        "dst": 4,
        "weight": 0.0515,
        "locked": false
      },
      {
        "src": 9,
        "dst": 5,
        "weight": 0.1876,
        "locked": false
      },
      {
        "src": 9,
        "dst": 6,
        "weight": 0.0399,
        "locked": false
      },
      {
        "src": 9,
        "dst": 7,
        "weight": -0.3393,
        "locked": false
      },
      {
        "src": 9,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 9,
        "weight": 0.678,
        "locked": false
      },
      {
        "src": 9,
        "dst": 10,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 11,
        "weight": -0.0325,
        "locked": false
      },
      {
        "src": 9,
        "dst": 14,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 15,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 17,
        "weight": 0.0959,
        "locked": false
      },
      {
        "src": 9,
        "dst": 18,
        "weight": -0.0095,
        "locked": false
      },
      {
        "src": 9,
        "dst": 21,
        "weight": -0.3396,
        "locked": false
      },
      {
        "src": 9,
        "dst": 22,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 24,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 26,
        "weight": -0.1469,
        "locked": false
      },
      {
        "src": 9,
        "dst": 29,
        "weight": 0.4551,
        "locked": false
      },
      {
        "src": 9,
        "dst": 30,
        "weight": -0.3764,
        "locked": false
      },
      {
        "src": 9,
        "dst": 31,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 0,
        "weight": 0.0573,
        "locked": false
      },
      {
        "src": 10,
        "dst": 1,
        "weight": -0.212,
        "locked": false
      },
      {
        "src": 10,
        "dst": 2,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 3,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 4,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 5,
        "weight": 0.3239,
        "locked": false
      },
      {
        "src": 10,
        "dst": 6,
        "weight": -0.532,
        "locked": false
      },
      {
        "src": 10,
        "dst": 7,
        "weight": -0.6174,
        "locked": false
      },
      {
        "src": 10,
        "dst": 8,
        "weight": 0.2843,
        "locked": false
      },
      {
        "src": 10,
        "dst": 10,
        "weight": 0.0962,
        "locked": false
      },
      {
        "src": 10,
        "dst": 11,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 12,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 13,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 14,
        "weight": -0.7957,
        "locked": false
      },
      {
        "src": 10,
        "dst": 15,
        "weight": -0.4344,
        "locked": false
      },
      {
        "src": 10,
        "dst": 17,
        "weight": 0.0481,
        "locked": false
      },
      {
        "src": 10,
        "dst": 18,
        "weight": -0.3787,
        "locked": false
      },
      {
        "src": 10,
        "dst": 21,
        "weight": 0.3865,
        "locked": false
      },
      {
        "src": 10,
        "dst": 23,
        "weight": -0.2873,
        "locked": false
      },
      {
        "src": 10,
        "dst": 24,
        "weight": -0.2141,
        "locked": false
      },
      {
        "src": 10,
        "dst": 25,
        "weight": 0.4339,
        "locked": false
      },
      {
        "src": 10,
        "dst": 26,
        "weight": -0.144,
        "locked": false
      },
      {
        "src": 10,
        "dst": 27,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 28,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 30,
        "weight": -0.2751,
        "locked": false
      },
      {
        "src": 11,
        "dst": 0,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 1,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 3,
        "weight": 0.0554,
        "locked": false
      },
      {
        "src": 11,
        "dst": 4,
        "weight": -0.3454,
        "locked": false
      },
      {
        "src": 11,
        "dst": 5,
        "weight": 0.0485,
        "locked": false
      },
      {
        "src": 11,
        "dst": 6,
        "weight": 0.0188,
        "locked": false
      },
      {
        "src": 11,
        "dst": 9,
        "weight": -0.1169,
        "locked": false
      },
      {
        "src": 11,
        "dst": 11,
        "weight": -0.0419,
        "locked": false
      },
      {
        "src": 11,
        "dst": 14,
        "weight": 0.3955,
        "locked": false
      },
      {
        "src": 11,
        "dst": 15,
        "weight": 0.0687,
        "locked": false
      },
      {
        "src": 11,
        "dst": 16,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 18,
        "weight": -0.1175,
        "locked": false
      },
      {
        "src": 11,
        "dst": 19,
        "weight": 0.5061,
        "locked": false
      },
      {
        "src": 11,
        "dst": 20,
        "weight": 0.4233,
        "locked": false
      },
      {
        "src": 11,
        "dst": 21,
        "weight": -0.1246,
        "locked": false
      },
      {
        "src": 11,
        "dst": 22,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 24,
        "weight": 0.5009,
        "locked": false
      },
      {
        "src": 11,
        "dst": 27,
        "weight": -0.3566,
        "locked": false
      },
      {
        "src": 11,
        "dst": 28,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 29,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 31,
        "weight": 0.1345,
        "locked": false
      },
      {
        "src": 12,
        "dst": 0,
        "weight": -0.1025,
        "locked": false
      },
      {
        "src": 12,
        "dst": 1,
        "weight": -0.4142,
        "locked": false
      },
      {
        "src": 12,
        "dst": 2,
        "weight": 0.0962,
        "locked": false
      },
      {
        "src": 12,
        "dst": 4,
        "weight": 0.082,
        "locked": false
      },
      {
        "src": 12,
        "dst": 5,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 12,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 12,
        "dst": 8,
        "weight": -0.1134,
        "locked": false
      },
      {
        "src": 12,
        "dst": 9,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 12,
        "dst": 11,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 12,
        "dst": 12,
        "weight": 0.065,
        "locked": false
      },
      {
        "src": 12,
        "dst": 14,
        "weight": -0.439,
        "locked": false
      },
      {
        "src": 12,
        "dst": 15,
        "weight": -0.2058,
        "locked": false
      },
      {
        "src": 12,
        "dst": 16,
        "weight": 0.3039,
        "locked": false
      },
      {
        "src": 12,
        "dst": 17,
        "weight": -0.7093,
        "locked": false
      },
      {
        "src": 12,
        "dst": 20,
        "weight": 0.0596,
        "locked": false
      },
      {
        "src": 12,
        "dst": 22,
        "weight": -0.0979,
        "locked": false
      },
      {
        "src": 12,
        "dst": 23,
        "weight": -0.3121,
        "locked": false
      },
      {
        "src": 12,
        "dst": 24,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 12,
        "dst": 26,
        "weight": 0.6362,
        "locked": false
      },
      {
        "src": 12,
        "dst": 28,
        "weight": 0.3756,
        "locked": false
      },
      {
        "src": 13,
        "dst": 0,
        "weight": -0.4774,
        "locked": false
      },
      {
        "src": 13,
        "dst": 1,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 2,
        "weight": 0.489,
        "locked": false
      },
      {
        "src": 13,
        "dst": 3,
        "weight": 0.1197,
        "locked": false
      },
      {
        "src": 13,
        "dst": 4,
        "weight": -0.4243,
        "locked": false
      },
      {
        "src": 13,
        "dst": 7,
        "weight": 0.4521,
        "locked": false
      },
      {
        "src": 13,
        "dst": 8,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 9,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 11,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 13,
        "weight": 0.0516,
        "locked": false
      },
      {
        "src": 13,
        "dst": 14,
        "weight": -0.355,
        "locked": false
      },
      {
        "src": 13,
        "dst": 15,
        "weight": 0.3901,
        "locked": false
      },
      {
        "src": 13,
        "dst": 17,
        "weight": 0.6699,
        "locked": false
      },
      {
        "src": 13,
        "dst": 18,
        "weight": -0.1424,
        "locked": false
      },
      {
        "src": 13,
        "dst": 19,
        "weight": -0.0944,
        "locked": false
      },
      {
        "src": 13,
        "dst": 20,
        "weight": -0.6418,
        "locked": false
      },
      {
        "src": 13,
        "dst": 21,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 22,
        "weight": -0.0914,
        "locked": false
      },
      {
        "src": 13,
        "dst": 23,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 24,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 25,
        "weight": -0.3123,
        "locked": false
      },
      {
        "src": 13,
        "dst": 26,
        "weight": -0.0807,
        "locked": false
      },
      {
        "src": 13,
        "dst": 27,
        "weight": 0.3892,
        "locked": false
      },
      {
        "src": 13,
        "dst": 29,
        "weight": -0.499,
        "locked": false
      },
      {
        "src": 13,
        "dst": 30,
        "weight": 0.6721,
        "locked": false
      },
      {
        "src": 13,
        "dst": 31,
        "weight": -0.19,
        "locked": false
      },
      {
        "src": 14,
        "dst": 1,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 2,
        "weight": -0.6863,
        "locked": false
      },
      {
        "src": 14,
        "dst": 3,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 4,
        "weight": -0.1745,
        "locked": false
      },
      {
        "src": 14,
        "dst": 5,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 7,
        "weight": 0.5175,
        "locked": false
      },
      {
        "src": 14,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 10,
        "weight": -0.1843,
        "locked": false
      },
      {
        "src": 14,
        "dst": 11,
        "weight": 0.2356,
        "locked": false
      },
      {
        "src": 14,
        "dst": 12,
        "weight": -0.0292,
        "locked": false
      },
      {
        "src": 14,
        "dst": 13,
        "weight": 0.2553,
        "locked": false
      },
      {
        "src": 14,
        "dst": 14,
        "weight": 0.3152,
        "locked": false
      },
      {
        "src": 14,
        "dst": 15,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 16,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 18,
        "weight": 0.0996,
        "locked": false
      },
      {
        "src": 14,
        "dst": 19,
        "weight": 0.2192,
        "locked": false
      },
      {
        "src": 14,
        "dst": 20,
        "weight": -0.462,
        "locked": false
      },
      {
        "src": 14,
        "dst": 21,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 22,
        "weight": -0.276,
        "locked": false
      },
      {
        "src": 14,
        "dst": 23,
        "weight": 0.0338,
        "locked": false
      },
      {
        "src": 14,
        "dst": 24,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 25,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 26,
        "weight": 0.0172,
        "locked": false
      },
      {
        "src": 14,
        "dst": 27,
        "weight": -0.0933,
        "locked": false
      },
      {
        "src": 14,
        "dst": 29,
        "weight": -0.0301,
        "locked": false
      },
      {
        "src": 15,
        "dst": 1,
        "weight": -0.3435,
        "locked": false
      },
      {
        "src": 15,
        "dst": 3,
        "weight": 0.0322,
        "locked": false
      },
      {
        "src": 15,
        "dst": 4,
        "weight": 0.4176,
        "locked": false
      },
      {
        "src": 15,
        "dst": 5,
        "weight": 0.6056,
        "locked": false
      },
      {
        "src": 15,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 15,
        "dst": 8,
        "weight": 0.865,
        "locked": false
      },
      {
        "src": 15,
        "dst": 10,
        "weight": -0.0328,
        "locked": false
      },
      {
        "src": 15,
        "dst": 11,
        "weight": -0.0962,
        "locked": false
      },
      {
        "src": 15,
        "dst": 12,
        "weight": 0.2862,
        "locked": false
      },
      {
        "src": 15,
        "dst": 13,
        "weight": -0.2968,
        "locked": false
      },
      {
        "src": 15,
        "dst": 15,
        "weight": 0.5284,
        "locked": false
      },
      {
        "src": 15,
        "dst": 16,
        "weight": 0.036,
        "locked": false
      },
      {
        "src": 15,
        "dst": 18,
        "weight": -0.2299,
        "locked": false
      },
      {
        "src": 15,
        "dst": 20,
        "weight": -0.2842,
        "locked": false
      },
      {
        "src": 15,
        "dst": 21,
        "weight": -0.3597,
        "locked": false
      },
      {
        "src": 15,
        "dst": 22,
        "weight": 0.0859,
        "locked": false
      },
      {
        "src": 15,
        "dst": 23,
        "weight": -0.1626,
        "locked": false
      },
      {
        "src": 15,
        "dst": 25,
        "weight": -0.8001,
        "locked": false
      },
      {
        "src": 15,
        "dst": 27,
        "weight": 0.3929,
        "locked": false
      },
      {
        "src": 15,
        "dst": 28,
        "weight": 0.1257,
        "locked": false
      },
      {
        "src": 15,
        "dst": 30,
        "weight": 0.6072,
        "locked": false
      },
      {
        "src": 16,
        "dst": 2,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 4,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 5,
        "weight": 0.2664,
        "locked": false
      },
      {
        "src": 16,
        "dst": 6,
        "weight": 0.0827,
        "locked": false
      },
      {
        "src": 16,
        "dst": 7,
        "weight": -0.4367,
        "locked": false
      },
      {
        "src": 16,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 9,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 10,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 12,
        "weight": -0.1179,
        "locked": false
      },
      {
        "src": 16,
        "dst": 15,
        "weight": 0.0012,
        "locked": false
      },
      {
        "src": 16,
        "dst": 16,
        "weight": 0.3585,
        "locked": false
      },
      {
        "src": 16,
        "dst": 17,
        "weight": -0.0559,
        "locked": false
      },
      {
        "src": 16,
        "dst": 18,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 19,
        "weight": -0.0755,
        "locked": false
      },
      {
        "src": 16,
        "dst": 20,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 21,
        "weight": 0.3955,
        "locked": false
      },
      {
        "src": 16,
        "dst": 22,
        "weight": 0.2593,
        "locked": false
      },
      {
        "src": 16,
        "dst": 23,
        "weight": -0.0958,
        "locked": false
      },
      {
        "src": 16,
        "dst": 24,
        "weight": 0.2009,
        "locked": false
      },
      {
        "src": 16,
        "dst": 25,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 26,
        "weight": 0.0776,
        "locked": false
      },
      {
        "src": 16,
        "dst": 27,
        "weight": 0.1525,
        "locked": false
      },
      {
        "src": 16,
        "dst": 29,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 30,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 31,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 0,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 1,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 2,
        "weight": 0.2608,
        "locked": false
      },
      {
        "src": 17,
        "dst": 3,
        "weight": 0.2542,
        "locked": false
      },
      {
        "src": 17,
        "dst": 5,
        "weight": -0.4563,
        "locked": false
      },
      {
        "src": 17,
        "dst": 6,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 8,
        "weight": 0.0701,
        "locked": false
      },
      {
        "src": 17,
        "dst": 9,
        "weight": -0.1526,
        "locked": false
      },
      {
        "src": 17,
        "dst": 10,
        "weight": -0.3964,
        "locked": false
      }
    ]
  },
  "curve": [
    {
      "step": 26,
      "phase": "task_0",
      "sealed_accs": {
        "0": 0.82
      },
      "mean_sealed_acc": 0.82,
      "params": 3434,
      "memory_floats": 1280
    },
    {
      "step": 52,
      "phase": "task_1",
      "sealed_accs": {
        "0": 0.12667,
        "1": 0.91333
      },
      "mean_sealed_acc": 0.52,
      "params": 5295,
      "memory_floats": 1280
    },
    {
      "step": 78,
      "phase": "task_2",
      "sealed_accs": {
        "0": 0.22889,
        "1": 0.81111,
        "2": 0.43556
      },
      "mean_sealed_acc": 0.49185,
      "params": 5295,
      "memory_floats": 1280
    },
    {
      "step": 78,
      "phase": "post_damage_immediate",
      "sealed_accs": {
        "0": 0.13556,
        "1": 0.43556,
        "2": 0.09778
      },
      "mean_sealed_acc": 0.22296,
      "params": 5295,
      "memory_floats": 1280
    },
    {
      "step": 108,
      "phase": "final_recovered",
      "sealed_accs": {
        "0": 0.18667,
        "1": 0.80444,
        "2": 0.53556
      },
      "mean_sealed_acc": 0.50889,
      "params": 7156,
      "memory_floats": 1280
    }
  ],
  "run_id": "smoke_s42",
  "config_file": "configs\\smoke.yaml"
};
