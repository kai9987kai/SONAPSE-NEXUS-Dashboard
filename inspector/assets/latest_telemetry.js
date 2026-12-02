window.SONAPSE_NEXUS_TELEMETRY = {
  "arm": "I",
  "mode": "evidence_guided",
  "seed": 1001,
  "metrics": {
    "final_composite_accuracy": 0.52593,
    "pre_damage_mean_accuracy": 0.48222,
    "damaged_mean_accuracy": 0.31926,
    "final_task2_accuracy": 0.54444,
    "old_task_retention_ratio": 0.58417,
    "backward_transfer": -0.36778,
    "forgetting": 0.36778,
    "relative_recovery_task2": 2.05333,
    "relative_recovery_all": 1.26818,
    "recovery_steps_to_80pct": 3,
    "transactions_attempted": 4,
    "transactions_committed": 3,
    "transactions_rejected": 1,
    "intervention_acceptance_rate": 0.75,
    "wasted_adaptation_steps": 8,
    "final_parameter_count": 5508,
    "memory_floats_used": 1280
  },
  "sealed_task_accuracies": {
    "0": 0.25778,
    "1": 0.77556,
    "2": 0.54444
  },
  "resources": {
    "elapsed_seconds": 10.0475,
    "peak_rss_mb": 453.44,
    "free_disk_gb": 18.996,
    "min_observed_free_disk_gb": 18.966,
    "training_steps": 165,
    "adaptation_steps": 48,
    "simulation_rollout_steps": 0,
    "pretrained_donor_steps": 70,
    "total_accounted_steps_with_donors": 283,
    "environment_interactions": 5280,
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
      "transaction_id": "tx_0060_8a8d1203",
      "step": 60,
      "diagnostic_trigger": "common_mode_failure",
      "action": "graft_verified_specialist",
      "mechanism": "tether_ii_cross_channel_fallback",
      "supporting_experiment_ids": [
        "c3_t1_damage_two_soft",
        "c3_t1_damage_two_correlated",
        "c4_tether_vs_iit_worst_recoverable",
        "c5_tether2_tether_fallback_damage_common_n1"
      ],
      "predicted_utility": 0.63795,
      "predicted_perf_delta": 0.18869,
      "predicted_uncertainty": 0.32926,
      "estimated_cost": 0.12,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.51214,
        "candidate_composite_score": 0.54644,
        "score_delta": 0.0343,
        "reference_current_acc": 0.38085,
        "candidate_current_acc": 0.88419,
        "reference_old_acc": 0.67261,
        "candidate_old_acc": 0.13363,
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
      "transaction_id": "tx_0075_7fb46506",
      "step": 75,
      "diagnostic_trigger": "catastrophic_forgetting",
      "action": "freeze_important_subgraph",
      "mechanism": "importance_subgraph_freeze",
      "supporting_experiment_ids": [
        "c2_iia_08_repair_memory_protected_subgraph",
        "c3_m1_roll_vs_random",
        "c3_m1_roll_vs_unlocked",
        "c3_m1_perm_vs_random",
        "c3_m1_perm_vs_unlocked",
        "c3_m1_xor_vs_random"
      ],
      "predicted_utility": 0.09237,
      "predicted_perf_delta": 0.05617,
      "predicted_uncertainty": 0.10249,
      "estimated_cost": 0.04,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.56826,
        "candidate_composite_score": 0.6,
        "score_delta": 0.03174,
        "reference_current_acc": 0.82183,
        "candidate_current_acc": 0.88864,
        "reference_old_acc": 0.25835,
        "candidate_old_acc": 0.24722,
        "is_numerically_stable": true,
        "within_resource_limits": true,
        "adaptation_steps_spent": 8,
        "accepted": true,
        "rejection_reason": null
      },
      "committed": true,
      "rolled_back": false,
      "error_message": null
    },
    {
      "transaction_id": "tx_0090_cf21f320",
      "step": 90,
      "diagnostic_trigger": "catastrophic_forgetting",
      "action": "freeze_important_subgraph",
      "mechanism": "importance_subgraph_freeze",
      "supporting_experiment_ids": [
        "c2_iia_08_repair_memory_protected_subgraph",
        "c3_m1_roll_vs_random",
        "c3_m1_roll_vs_unlocked",
        "c3_m1_perm_vs_random",
        "c3_m1_perm_vs_unlocked",
        "c3_m1_xor_vs_random"
      ],
      "predicted_utility": 0.09105,
      "predicted_perf_delta": 0.05568,
      "predicted_uncertainty": 0.1021,
      "estimated_cost": 0.04,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.62906,
        "candidate_composite_score": 0.60423,
        "score_delta": -0.02483,
        "reference_current_acc": 0.88864,
        "candidate_current_acc": 0.87082,
        "reference_old_acc": 0.3118,
        "candidate_old_acc": 0.2784,
        "is_numerically_stable": true,
        "within_resource_limits": true,
        "adaptation_steps_spent": 8,
        "accepted": false,
        "rejection_reason": "insufficient_validation_gain(delta=-0.0248 < 0.0020)"
      },
      "committed": false,
      "rolled_back": true,
      "error_message": null
    },
    {
      "transaction_id": "tx_0105_c3fb3ce7",
      "step": 105,
      "diagnostic_trigger": "common_mode_failure",
      "action": "graft_verified_specialist",
      "mechanism": "tether_ii_cross_channel_fallback",
      "supporting_experiment_ids": [
        "c3_t1_damage_two_soft",
        "c3_t1_damage_two_correlated",
        "c4_tether_vs_iit_worst_recoverable",
        "c5_tether2_tether_fallback_damage_common_n1"
      ],
      "predicted_utility": 0.51106,
      "predicted_perf_delta": 0.15613,
      "predicted_uncertainty": 0.26509,
      "estimated_cost": 0.12,
      "simulation_screen_score": null,
      "validation": {
        "reference_composite_score": 0.33241,
        "candidate_composite_score": 0.33463,
        "score_delta": 0.00223,
        "reference_current_acc": 0.14699,
        "candidate_current_acc": 0.16927,
        "reference_old_acc": 0.55902,
        "candidate_old_acc": 0.53675,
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
        "current_val_acc": 0.82628,
        "old_task_retention": 1.0,
        "forgetting_gap": 0.0,
        "damage_drop": 0.0,
        "disagreement": 0.16258,
        "spectral_radius": 1.10739,
        "effective_rank_ratio": 0.17211
      },
      "causal_attributions": {
        "reg_0": 0.31025,
        "reg_1": 0.43011,
        "reg_2": 0.41327
      },
      "recommended_actions": [
        "no_op"
      ]
    },
    {
      "step": 30,
      "primary_failure": "healthy",
      "secondary_failures": [],
      "confidence": 0.8,
      "severity": 0.0,
      "metrics": {
        "current_val_acc": 0.88641,
        "old_task_retention": 1.0,
        "forgetting_gap": 0.0,
        "damage_drop": 0.0,
        "disagreement": 0.1069,
        "spectral_radius": 2.04839,
        "effective_rank_ratio": 0.20726
      },
      "causal_attributions": {
        "reg_0": 0.27404,
        "reg_1": 0.2919,
        "reg_2": 0.25552
      },
      "recommended_actions": [
        "no_op"
      ]
    },
    {
      "step": 45,
      "primary_failure": "unstable_recurrent_dynamics",
      "secondary_failures": [],
      "confidence": 0.95,
      "severity": 0.95,
      "metrics": {
        "current_val_acc": 0.84633,
        "old_task_retention": 1.0,
        "forgetting_gap": 0.0,
        "damage_drop": 0.0,
        "disagreement": 0.16927,
        "spectral_radius": 2.24474,
        "effective_rank_ratio": 0.24763
      },
      "causal_attributions": {
        "reg_0": 0.29701,
        "reg_1": 0.15211,
        "reg_2": 0.21091
      },
      "recommended_actions": [
        "stabilise_dynamics_and_lr",
        "restore_checkpoint"
      ]
    },
    {
      "step": 60,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.38085,
        "old_task_retention": 0.75879,
        "forgetting_gap": 0.21381,
        "damage_drop": 0.0,
        "disagreement": 0.61247,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.15026
      },
      "causal_attributions": {
        "reg_0": 0.42001,
        "reg_1": 0.32981,
        "reg_2": 0.07183
      },
      "recommended_actions": [
        "graft_verified_specialist"
      ]
    },
    {
      "step": 75,
      "primary_failure": "catastrophic_forgetting",
      "secondary_failures": [],
      "confidence": 0.95,
      "severity": 0.6281,
      "metrics": {
        "current_val_acc": 0.82183,
        "old_task_retention": 0.29146,
        "forgetting_gap": 0.62806,
        "damage_drop": 0.0,
        "disagreement": 0.65479,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.15026
      },
      "causal_attributions": {
        "reg_0": 0.0,
        "reg_1": 0.0,
        "reg_2": 0.0
      },
      "recommended_actions": [
        "activate_memory_replay",
        "freeze_important_subgraph"
      ]
    },
    {
      "step": 90,
      "primary_failure": "catastrophic_forgetting",
      "secondary_failures": [],
      "confidence": 0.95,
      "severity": 0.5746,
      "metrics": {
        "current_val_acc": 0.88864,
        "old_task_retention": 0.35176,
        "forgetting_gap": 0.57461,
        "damage_drop": 0.0,
        "disagreement": 0.61915,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.15026
      },
      "causal_attributions": {
        "reg_0": 0.0,
        "reg_1": 0.0,
        "reg_2": 0.0
      },
      "recommended_actions": [
        "activate_memory_replay",
        "freeze_important_subgraph"
      ]
    },
    {
      "step": 105,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.14699,
        "old_task_retention": 0.62952,
        "forgetting_gap": 0.32851,
        "damage_drop": 0.0,
        "disagreement": 0.9265,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.12898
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
      "step": 120,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.30512,
        "old_task_retention": 0.58687,
        "forgetting_gap": 0.36637,
        "damage_drop": 0.0,
        "disagreement": 0.68374,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.12898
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
      "step": 135,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.38976,
        "old_task_retention": 0.5881,
        "forgetting_gap": 0.36526,
        "damage_drop": 0.0,
        "disagreement": 0.86414,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.12898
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
      "step": 136,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.19822,
        "old_task_retention": 0.42633,
        "forgetting_gap": 0.50891,
        "damage_drop": 0.19154,
        "disagreement": 0.98664,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.12898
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
      "step": 147,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.32962,
        "old_task_retention": 0.5542,
        "forgetting_gap": 0.39532,
        "damage_drop": 0.0,
        "disagreement": 1.0,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.12898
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
      "step": 159,
      "primary_failure": "common_mode_failure",
      "secondary_failures": [
        "catastrophic_forgetting"
      ],
      "confidence": 0.92,
      "severity": 0.75,
      "metrics": {
        "current_val_acc": 0.49666,
        "old_task_retention": 0.56423,
        "forgetting_gap": 0.38641,
        "damage_drop": 0.0,
        "disagreement": 1.0,
        "spectral_radius": 2.00245,
        "effective_rank_ratio": 0.12898
      },
      "causal_attributions": {
        "reg_0": 0.0,
        "reg_1": 0.0,
        "reg_2": 0.0
      },
      "recommended_actions": [
        "graft_verified_specialist"
      ]
    }
  ],
  "topology": {
    "hidden_dim": 24,
    "num_regions": 3,
    "dynamics_type": "standard_leaky",
    "dual_soma_enabled": false,
    "parameter_count": 5508,
    "active_synapses": 434,
    "locked_fraction": 0.0799,
    "core_readout_gate": 0.0,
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
        "weight": 0.4135,
        "locked": false
      },
      {
        "src": 0,
        "dst": 1,
        "weight": 0.1706,
        "locked": true
      },
      {
        "src": 0,
        "dst": 2,
        "weight": -0.0535,
        "locked": false
      },
      {
        "src": 0,
        "dst": 3,
        "weight": 0.2883,
        "locked": false
      },
      {
        "src": 0,
        "dst": 4,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 6,
        "weight": -0.2543,
        "locked": false
      },
      {
        "src": 0,
        "dst": 8,
        "weight": -0.7447,
        "locked": false
      },
      {
        "src": 0,
        "dst": 9,
        "weight": 0.2763,
        "locked": false
      },
      {
        "src": 0,
        "dst": 10,
        "weight": 0.1937,
        "locked": false
      },
      {
        "src": 0,
        "dst": 11,
        "weight": 0.1549,
        "locked": false
      },
      {
        "src": 0,
        "dst": 12,
        "weight": -0.1121,
        "locked": false
      },
      {
        "src": 0,
        "dst": 13,
        "weight": -0.0,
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
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 0,
        "dst": 16,
        "weight": -0.0895,
        "locked": false
      },
      {
        "src": 0,
        "dst": 17,
        "weight": -0.8745,
        "locked": true
      },
      {
        "src": 0,
        "dst": 20,
        "weight": 0.1589,
        "locked": false
      },
      {
        "src": 0,
        "dst": 21,
        "weight": 0.173,
        "locked": false
      },
      {
        "src": 0,
        "dst": 22,
        "weight": 0.2823,
        "locked": false
      },
      {
        "src": 0,
        "dst": 23,
        "weight": -0.1637,
        "locked": false
      },
      {
        "src": 1,
        "dst": 0,
        "weight": -0.0127,
        "locked": false
      },
      {
        "src": 1,
        "dst": 1,
        "weight": 0.6317,
        "locked": true
      },
      {
        "src": 1,
        "dst": 2,
        "weight": -0.2914,
        "locked": false
      },
      {
        "src": 1,
        "dst": 3,
        "weight": 0.2891,
        "locked": false
      },
      {
        "src": 1,
        "dst": 5,
        "weight": -0.2238,
        "locked": false
      },
      {
        "src": 1,
        "dst": 6,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 7,
        "weight": 0.2338,
        "locked": false
      },
      {
        "src": 1,
        "dst": 9,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 10,
        "weight": -0.1229,
        "locked": false
      },
      {
        "src": 1,
        "dst": 11,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 12,
        "weight": 0.1554,
        "locked": false
      },
      {
        "src": 1,
        "dst": 13,
        "weight": -0.1201,
        "locked": false
      },
      {
        "src": 1,
        "dst": 14,
        "weight": -0.5597,
        "locked": false
      },
      {
        "src": 1,
        "dst": 15,
        "weight": 0.0524,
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
        "dst": 17,
        "weight": 0.0627,
        "locked": false
      },
      {
        "src": 1,
        "dst": 18,
        "weight": 0.1328,
        "locked": false
      },
      {
        "src": 1,
        "dst": 19,
        "weight": -0.0014,
        "locked": false
      },
      {
        "src": 1,
        "dst": 20,
        "weight": 0.4998,
        "locked": false
      },
      {
        "src": 1,
        "dst": 21,
        "weight": -0.4722,
        "locked": false
      },
      {
        "src": 1,
        "dst": 22,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 1,
        "dst": 23,
        "weight": -0.4459,
        "locked": false
      },
      {
        "src": 2,
        "dst": 0,
        "weight": 0.4561,
        "locked": false
      },
      {
        "src": 2,
        "dst": 1,
        "weight": -0.5692,
        "locked": true
      },
      {
        "src": 2,
        "dst": 2,
        "weight": 0.2632,
        "locked": false
      },
      {
        "src": 2,
        "dst": 3,
        "weight": -0.1492,
        "locked": false
      },
      {
        "src": 2,
        "dst": 4,
        "weight": 0.0,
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
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 7,
        "weight": -0.187,
        "locked": false
      },
      {
        "src": 2,
        "dst": 8,
        "weight": 0.4938,
        "locked": false
      },
      {
        "src": 2,
        "dst": 9,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 10,
        "weight": 0.0,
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
        "dst": 13,
        "weight": 0.1555,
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
        "dst": 16,
        "weight": 0.2706,
        "locked": false
      },
      {
        "src": 2,
        "dst": 18,
        "weight": 0.3027,
        "locked": false
      },
      {
        "src": 2,
        "dst": 19,
        "weight": 0.5101,
        "locked": false
      },
      {
        "src": 2,
        "dst": 20,
        "weight": -0.2045,
        "locked": false
      },
      {
        "src": 2,
        "dst": 22,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 2,
        "dst": 23,
        "weight": -0.4716,
        "locked": false
      },
      {
        "src": 3,
        "dst": 0,
        "weight": 0.0841,
        "locked": false
      },
      {
        "src": 3,
        "dst": 1,
        "weight": 0.314,
        "locked": true
      },
      {
        "src": 3,
        "dst": 2,
        "weight": -0.1252,
        "locked": false
      },
      {
        "src": 3,
        "dst": 3,
        "weight": 0.8949,
        "locked": false
      },
      {
        "src": 3,
        "dst": 4,
        "weight": -0.0633,
        "locked": false
      },
      {
        "src": 3,
        "dst": 5,
        "weight": 0.1268,
        "locked": false
      },
      {
        "src": 3,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 7,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 8,
        "weight": -0.2245,
        "locked": false
      },
      {
        "src": 3,
        "dst": 10,
        "weight": -0.4152,
        "locked": false
      },
      {
        "src": 3,
        "dst": 11,
        "weight": -0.563,
        "locked": false
      },
      {
        "src": 3,
        "dst": 13,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 14,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 15,
        "weight": -0.4208,
        "locked": false
      },
      {
        "src": 3,
        "dst": 16,
        "weight": -0.065,
        "locked": false
      },
      {
        "src": 3,
        "dst": 17,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 3,
        "dst": 18,
        "weight": 0.4629,
        "locked": false
      },
      {
        "src": 3,
        "dst": 19,
        "weight": -0.102,
        "locked": false
      },
      {
        "src": 3,
        "dst": 20,
        "weight": -0.167,
        "locked": false
      },
      {
        "src": 3,
        "dst": 23,
        "weight": -0.9285,
        "locked": true
      },
      {
        "src": 4,
        "dst": 1,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 4,
        "dst": 3,
        "weight": 0.0027,
        "locked": false
      },
      {
        "src": 4,
        "dst": 4,
        "weight": 0.2625,
        "locked": false
      },
      {
        "src": 4,
        "dst": 5,
        "weight": -0.6341,
        "locked": false
      },
      {
        "src": 4,
        "dst": 6,
        "weight": 0.0402,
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
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 4,
        "dst": 9,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 4,
        "dst": 12,
        "weight": 0.3719,
        "locked": false
      },
      {
        "src": 4,
        "dst": 15,
        "weight": 0.1143,
        "locked": false
      },
      {
        "src": 4,
        "dst": 16,
        "weight": 0.4729,
        "locked": false
      },
      {
        "src": 4,
        "dst": 17,
        "weight": -0.0868,
        "locked": false
      },
      {
        "src": 4,
        "dst": 18,
        "weight": -0.3053,
        "locked": false
      },
      {
        "src": 4,
        "dst": 19,
        "weight": 0.1835,
        "locked": false
      },
      {
        "src": 4,
        "dst": 20,
        "weight": -0.3768,
        "locked": false
      },
      {
        "src": 4,
        "dst": 21,
        "weight": -0.1717,
        "locked": false
      },
      {
        "src": 4,
        "dst": 22,
        "weight": -0.4398,
        "locked": false
      },
      {
        "src": 4,
        "dst": 23,
        "weight": 0.1424,
        "locked": false
      },
      {
        "src": 5,
        "dst": 0,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 5,
        "dst": 1,
        "weight": -0.023,
        "locked": false
      },
      {
        "src": 5,
        "dst": 3,
        "weight": 0.4391,
        "locked": false
      },
      {
        "src": 5,
        "dst": 4,
        "weight": 0.1139,
        "locked": false
      },
      {
        "src": 5,
        "dst": 5,
        "weight": 0.432,
        "locked": false
      },
      {
        "src": 5,
        "dst": 6,
        "weight": -0.0652,
        "locked": false
      },
      {
        "src": 5,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 5,
        "dst": 9,
        "weight": 0.1645,
        "locked": false
      },
      {
        "src": 5,
        "dst": 10,
        "weight": -0.0349,
        "locked": false
      },
      {
        "src": 5,
        "dst": 12,
        "weight": -0.8881,
        "locked": false
      },
      {
        "src": 5,
        "dst": 14,
        "weight": 0.1429,
        "locked": false
      },
      {
        "src": 5,
        "dst": 15,
        "weight": 0.4524,
        "locked": true
      },
      {
        "src": 5,
        "dst": 20,
        "weight": -0.3242,
        "locked": false
      },
      {
        "src": 5,
        "dst": 22,
        "weight": 0.5461,
        "locked": false
      },
      {
        "src": 5,
        "dst": 23,
        "weight": 0.0303,
        "locked": true
      },
      {
        "src": 6,
        "dst": 0,
        "weight": -0.4076,
        "locked": false
      },
      {
        "src": 6,
        "dst": 4,
        "weight": -0.4504,
        "locked": false
      },
      {
        "src": 6,
        "dst": 5,
        "weight": -0.3854,
        "locked": false
      },
      {
        "src": 6,
        "dst": 6,
        "weight": 0.4285,
        "locked": false
      },
      {
        "src": 6,
        "dst": 7,
        "weight": 0.155,
        "locked": false
      },
      {
        "src": 6,
        "dst": 8,
        "weight": 0.4113,
        "locked": false
      },
      {
        "src": 6,
        "dst": 10,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 12,
        "weight": -0.1332,
        "locked": false
      },
      {
        "src": 6,
        "dst": 14,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 15,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 6,
        "dst": 17,
        "weight": 0.3515,
        "locked": false
      },
      {
        "src": 6,
        "dst": 19,
        "weight": -0.3735,
        "locked": false
      },
      {
        "src": 6,
        "dst": 20,
        "weight": 0.1883,
        "locked": false
      },
      {
        "src": 6,
        "dst": 22,
        "weight": -0.6119,
        "locked": false
      },
      {
        "src": 6,
        "dst": 23,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 0,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 1,
        "weight": -0.6843,
        "locked": true
      },
      {
        "src": 7,
        "dst": 2,
        "weight": 0.0243,
        "locked": false
      },
      {
        "src": 7,
        "dst": 6,
        "weight": -0.0229,
        "locked": false
      },
      {
        "src": 7,
        "dst": 7,
        "weight": 0.3319,
        "locked": false
      },
      {
        "src": 7,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 10,
        "weight": -0.3026,
        "locked": false
      },
      {
        "src": 7,
        "dst": 11,
        "weight": 0.053,
        "locked": false
      },
      {
        "src": 7,
        "dst": 12,
        "weight": -0.2154,
        "locked": false
      },
      {
        "src": 7,
        "dst": 13,
        "weight": -0.0838,
        "locked": false
      },
      {
        "src": 7,
        "dst": 14,
        "weight": -0.4213,
        "locked": false
      },
      {
        "src": 7,
        "dst": 16,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 17,
        "weight": -0.029,
        "locked": false
      },
      {
        "src": 7,
        "dst": 18,
        "weight": -0.195,
        "locked": false
      },
      {
        "src": 7,
        "dst": 21,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 22,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 7,
        "dst": 23,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 0,
        "weight": -0.2089,
        "locked": false
      },
      {
        "src": 8,
        "dst": 1,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 2,
        "weight": 0.1993,
        "locked": false
      },
      {
        "src": 8,
        "dst": 3,
        "weight": -0.5692,
        "locked": true
      },
      {
        "src": 8,
        "dst": 6,
        "weight": 0.1135,
        "locked": false
      },
      {
        "src": 8,
        "dst": 8,
        "weight": 0.1461,
        "locked": false
      },
      {
        "src": 8,
        "dst": 9,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 11,
        "weight": 0.0658,
        "locked": false
      },
      {
        "src": 8,
        "dst": 12,
        "weight": -0.3156,
        "locked": false
      },
      {
        "src": 8,
        "dst": 16,
        "weight": -0.1076,
        "locked": false
      },
      {
        "src": 8,
        "dst": 17,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 8,
        "dst": 18,
        "weight": -0.0337,
        "locked": false
      },
      {
        "src": 8,
        "dst": 19,
        "weight": -0.2282,
        "locked": false
      },
      {
        "src": 8,
        "dst": 21,
        "weight": 0.6809,
        "locked": true
      },
      {
        "src": 8,
        "dst": 23,
        "weight": 0.4712,
        "locked": false
      },
      {
        "src": 9,
        "dst": 0,
        "weight": 0.5312,
        "locked": false
      },
      {
        "src": 9,
        "dst": 5,
        "weight": 0.1627,
        "locked": false
      },
      {
        "src": 9,
        "dst": 7,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 9,
        "weight": 0.3275,
        "locked": false
      },
      {
        "src": 9,
        "dst": 11,
        "weight": -0.2299,
        "locked": false
      },
      {
        "src": 9,
        "dst": 12,
        "weight": -0.4969,
        "locked": false
      },
      {
        "src": 9,
        "dst": 13,
        "weight": 0.0,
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
        "weight": -0.4157,
        "locked": true
      },
      {
        "src": 9,
        "dst": 20,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 9,
        "dst": 21,
        "weight": 0.1416,
        "locked": false
      },
      {
        "src": 9,
        "dst": 23,
        "weight": -0.4326,
        "locked": false
      },
      {
        "src": 10,
        "dst": 0,
        "weight": 0.0736,
        "locked": false
      },
      {
        "src": 10,
        "dst": 1,
        "weight": -0.2639,
        "locked": false
      },
      {
        "src": 10,
        "dst": 3,
        "weight": 0.0251,
        "locked": false
      },
      {
        "src": 10,
        "dst": 4,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 5,
        "weight": -0.3677,
        "locked": false
      },
      {
        "src": 10,
        "dst": 7,
        "weight": 0.203,
        "locked": true
      },
      {
        "src": 10,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 9,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 10,
        "weight": 0.1851,
        "locked": false
      },
      {
        "src": 10,
        "dst": 11,
        "weight": 0.3272,
        "locked": false
      },
      {
        "src": 10,
        "dst": 15,
        "weight": 0.1845,
        "locked": false
      },
      {
        "src": 10,
        "dst": 16,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 10,
        "dst": 17,
        "weight": -0.123,
        "locked": false
      },
      {
        "src": 10,
        "dst": 19,
        "weight": 0.368,
        "locked": true
      },
      {
        "src": 10,
        "dst": 20,
        "weight": -0.0577,
        "locked": false
      },
      {
        "src": 10,
        "dst": 22,
        "weight": 0.041,
        "locked": false
      },
      {
        "src": 10,
        "dst": 23,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 0,
        "weight": -0.4863,
        "locked": false
      },
      {
        "src": 11,
        "dst": 3,
        "weight": 0.0544,
        "locked": false
      },
      {
        "src": 11,
        "dst": 4,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 5,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 6,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 7,
        "weight": 0.2372,
        "locked": false
      },
      {
        "src": 11,
        "dst": 8,
        "weight": -0.4223,
        "locked": false
      },
      {
        "src": 11,
        "dst": 9,
        "weight": -0.4585,
        "locked": false
      },
      {
        "src": 11,
        "dst": 10,
        "weight": 0.4142,
        "locked": false
      },
      {
        "src": 11,
        "dst": 11,
        "weight": 0.5007,
        "locked": false
      },
      {
        "src": 11,
        "dst": 12,
        "weight": -0.1947,
        "locked": false
      },
      {
        "src": 11,
        "dst": 13,
        "weight": -0.5768,
        "locked": false
      },
      {
        "src": 11,
        "dst": 14,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 11,
        "dst": 15,
        "weight": -0.1819,
        "locked": false
      },
      {
        "src": 11,
        "dst": 16,
        "weight": -0.0243,
        "locked": false
      },
      {
        "src": 11,
        "dst": 17,
        "weight": -0.3978,
        "locked": false
      },
      {
        "src": 11,
        "dst": 19,
        "weight": -0.2793,
        "locked": false
      },
      {
        "src": 11,
        "dst": 21,
        "weight": 0.0549,
        "locked": false
      },
      {
        "src": 11,
        "dst": 22,
        "weight": 0.2575,
        "locked": false
      },
      {
        "src": 11,
        "dst": 23,
        "weight": 0.0423,
        "locked": false
      },
      {
        "src": 12,
        "dst": 0,
        "weight": 0.2632,
        "locked": false
      },
      {
        "src": 12,
        "dst": 1,
        "weight": 0.163,
        "locked": false
      },
      {
        "src": 12,
        "dst": 3,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 12,
        "dst": 4,
        "weight": 0.1253,
        "locked": false
      },
      {
        "src": 12,
        "dst": 5,
        "weight": -0.1316,
        "locked": false
      },
      {
        "src": 12,
        "dst": 6,
        "weight": -0.39,
        "locked": true
      },
      {
        "src": 12,
        "dst": 7,
        "weight": 0.0424,
        "locked": false
      },
      {
        "src": 12,
        "dst": 8,
        "weight": 0.0816,
        "locked": false
      },
      {
        "src": 12,
        "dst": 9,
        "weight": 0.0473,
        "locked": false
      },
      {
        "src": 12,
        "dst": 11,
        "weight": 0.1994,
        "locked": false
      },
      {
        "src": 12,
        "dst": 12,
        "weight": 0.2942,
        "locked": false
      },
      {
        "src": 12,
        "dst": 13,
        "weight": 0.108,
        "locked": false
      },
      {
        "src": 12,
        "dst": 14,
        "weight": -0.0083,
        "locked": false
      },
      {
        "src": 12,
        "dst": 15,
        "weight": -0.0223,
        "locked": false
      },
      {
        "src": 12,
        "dst": 16,
        "weight": -0.3908,
        "locked": false
      },
      {
        "src": 12,
        "dst": 17,
        "weight": -0.1834,
        "locked": false
      },
      {
        "src": 12,
        "dst": 18,
        "weight": -0.0756,
        "locked": false
      },
      {
        "src": 12,
        "dst": 19,
        "weight": 0.1883,
        "locked": true
      },
      {
        "src": 12,
        "dst": 20,
        "weight": 0.153,
        "locked": false
      },
      {
        "src": 12,
        "dst": 23,
        "weight": 0.6279,
        "locked": true
      },
      {
        "src": 13,
        "dst": 1,
        "weight": -0.0667,
        "locked": false
      },
      {
        "src": 13,
        "dst": 2,
        "weight": -0.1338,
        "locked": false
      },
      {
        "src": 13,
        "dst": 5,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 6,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 7,
        "weight": -0.2498,
        "locked": true
      },
      {
        "src": 13,
        "dst": 8,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 10,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 13,
        "dst": 11,
        "weight": -0.3334,
        "locked": false
      },
      {
        "src": 13,
        "dst": 12,
        "weight": -0.4725,
        "locked": false
      },
      {
        "src": 13,
        "dst": 13,
        "weight": 0.4064,
        "locked": false
      },
      {
        "src": 13,
        "dst": 14,
        "weight": 0.1765,
        "locked": false
      },
      {
        "src": 13,
        "dst": 15,
        "weight": 0.3798,
        "locked": true
      },
      {
        "src": 13,
        "dst": 19,
        "weight": 0.2419,
        "locked": false
      },
      {
        "src": 13,
        "dst": 20,
        "weight": -0.1753,
        "locked": false
      },
      {
        "src": 13,
        "dst": 21,
        "weight": -0.0921,
        "locked": false
      },
      {
        "src": 13,
        "dst": 22,
        "weight": 0.213,
        "locked": false
      },
      {
        "src": 13,
        "dst": 23,
        "weight": -0.4722,
        "locked": false
      },
      {
        "src": 14,
        "dst": 1,
        "weight": -0.3092,
        "locked": true
      },
      {
        "src": 14,
        "dst": 4,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 5,
        "weight": 0.1964,
        "locked": false
      },
      {
        "src": 14,
        "dst": 7,
        "weight": -0.5945,
        "locked": true
      },
      {
        "src": 14,
        "dst": 8,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 9,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 10,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 12,
        "weight": -0.4059,
        "locked": false
      },
      {
        "src": 14,
        "dst": 13,
        "weight": 0.3364,
        "locked": false
      },
      {
        "src": 14,
        "dst": 14,
        "weight": 0.5397,
        "locked": false
      },
      {
        "src": 14,
        "dst": 17,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 14,
        "dst": 18,
        "weight": 0.706,
        "locked": true
      },
      {
        "src": 14,
        "dst": 19,
        "weight": 0.3577,
        "locked": false
      },
      {
        "src": 14,
        "dst": 21,
        "weight": -0.1882,
        "locked": false
      },
      {
        "src": 15,
        "dst": 1,
        "weight": 0.0841,
        "locked": false
      },
      {
        "src": 15,
        "dst": 3,
        "weight": 0.3625,
        "locked": false
      },
      {
        "src": 15,
        "dst": 4,
        "weight": -0.1174,
        "locked": false
      },
      {
        "src": 15,
        "dst": 5,
        "weight": 0.1605,
        "locked": false
      },
      {
        "src": 15,
        "dst": 7,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 15,
        "dst": 8,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 15,
        "dst": 10,
        "weight": 0.2321,
        "locked": false
      },
      {
        "src": 15,
        "dst": 11,
        "weight": -0.1671,
        "locked": false
      },
      {
        "src": 15,
        "dst": 12,
        "weight": -0.0743,
        "locked": false
      },
      {
        "src": 15,
        "dst": 13,
        "weight": 0.2561,
        "locked": false
      },
      {
        "src": 15,
        "dst": 15,
        "weight": 0.9973,
        "locked": true
      },
      {
        "src": 15,
        "dst": 16,
        "weight": 0.0184,
        "locked": false
      },
      {
        "src": 15,
        "dst": 17,
        "weight": 1.0055,
        "locked": true
      },
      {
        "src": 15,
        "dst": 18,
        "weight": 0.2559,
        "locked": false
      },
      {
        "src": 15,
        "dst": 20,
        "weight": -0.4605,
        "locked": false
      },
      {
        "src": 15,
        "dst": 21,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 15,
        "dst": 23,
        "weight": -0.1723,
        "locked": false
      },
      {
        "src": 16,
        "dst": 0,
        "weight": 0.0631,
        "locked": false
      },
      {
        "src": 16,
        "dst": 2,
        "weight": 0.3287,
        "locked": false
      },
      {
        "src": 16,
        "dst": 3,
        "weight": 0.0982,
        "locked": false
      },
      {
        "src": 16,
        "dst": 4,
        "weight": 0.0108,
        "locked": false
      },
      {
        "src": 16,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 8,
        "weight": -0.6058,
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
        "dst": 11,
        "weight": 0.0291,
        "locked": false
      },
      {
        "src": 16,
        "dst": 12,
        "weight": 0.0884,
        "locked": false
      },
      {
        "src": 16,
        "dst": 13,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 14,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 15,
        "weight": -0.256,
        "locked": false
      },
      {
        "src": 16,
        "dst": 16,
        "weight": 0.4683,
        "locked": false
      },
      {
        "src": 16,
        "dst": 17,
        "weight": -0.3553,
        "locked": false
      },
      {
        "src": 16,
        "dst": 19,
        "weight": 0.0831,
        "locked": false
      },
      {
        "src": 16,
        "dst": 20,
        "weight": -0.0079,
        "locked": false
      },
      {
        "src": 16,
        "dst": 21,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 16,
        "dst": 22,
        "weight": -0.0548,
        "locked": false
      },
      {
        "src": 16,
        "dst": 23,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 0,
        "weight": 0.336,
        "locked": false
      },
      {
        "src": 17,
        "dst": 1,
        "weight": 0.1556,
        "locked": false
      },
      {
        "src": 17,
        "dst": 2,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 4,
        "weight": 0.9559,
        "locked": true
      },
      {
        "src": 17,
        "dst": 5,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 6,
        "weight": 0.3525,
        "locked": true
      },
      {
        "src": 17,
        "dst": 7,
        "weight": -0.1777,
        "locked": false
      },
      {
        "src": 17,
        "dst": 9,
        "weight": 0.1853,
        "locked": false
      },
      {
        "src": 17,
        "dst": 10,
        "weight": 0.8766,
        "locked": false
      },
      {
        "src": 17,
        "dst": 11,
        "weight": 0.3669,
        "locked": false
      },
      {
        "src": 17,
        "dst": 12,
        "weight": -0.2501,
        "locked": false
      },
      {
        "src": 17,
        "dst": 13,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 15,
        "weight": 0.0647,
        "locked": false
      },
      {
        "src": 17,
        "dst": 16,
        "weight": 0.5709,
        "locked": false
      },
      {
        "src": 17,
        "dst": 17,
        "weight": 0.451,
        "locked": false
      },
      {
        "src": 17,
        "dst": 18,
        "weight": -0.1185,
        "locked": false
      },
      {
        "src": 17,
        "dst": 19,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 20,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 21,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 22,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 17,
        "dst": 23,
        "weight": -0.1366,
        "locked": false
      },
      {
        "src": 18,
        "dst": 0,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 18,
        "dst": 1,
        "weight": 0.4847,
        "locked": true
      },
      {
        "src": 18,
        "dst": 2,
        "weight": -0.4199,
        "locked": false
      },
      {
        "src": 18,
        "dst": 3,
        "weight": 0.0169,
        "locked": false
      },
      {
        "src": 18,
        "dst": 4,
        "weight": -0.0121,
        "locked": false
      },
      {
        "src": 18,
        "dst": 7,
        "weight": -0.6862,
        "locked": true
      },
      {
        "src": 18,
        "dst": 8,
        "weight": -0.3495,
        "locked": false
      },
      {
        "src": 18,
        "dst": 9,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 18,
        "dst": 11,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 18,
        "dst": 12,
        "weight": 0.3534,
        "locked": false
      },
      {
        "src": 18,
        "dst": 13,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 18,
        "dst": 14,
        "weight": 0.0943,
        "locked": false
      },
      {
        "src": 18,
        "dst": 15,
        "weight": 0.2802,
        "locked": false
      },
      {
        "src": 18,
        "dst": 16,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 18,
        "dst": 17,
        "weight": 0.1694,
        "locked": false
      },
      {
        "src": 18,
        "dst": 18,
        "weight": 0.4382,
        "locked": false
      },
      {
        "src": 18,
        "dst": 19,
        "weight": 0.2544,
        "locked": false
      },
      {
        "src": 18,
        "dst": 21,
        "weight": 0.0713,
        "locked": false
      },
      {
        "src": 18,
        "dst": 23,
        "weight": 0.3328,
        "locked": true
      },
      {
        "src": 19,
        "dst": 0,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 19,
        "dst": 1,
        "weight": -0.1521,
        "locked": false
      },
      {
        "src": 19,
        "dst": 2,
        "weight": -0.0541,
        "locked": false
      },
      {
        "src": 19,
        "dst": 3,
        "weight": 0.2287,
        "locked": false
      },
      {
        "src": 19,
        "dst": 4,
        "weight": 0.2244,
        "locked": false
      },
      {
        "src": 19,
        "dst": 5,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 19,
        "dst": 6,
        "weight": -0.1975,
        "locked": false
      },
      {
        "src": 19,
        "dst": 7,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 19,
        "dst": 8,
        "weight": -0.4207,
        "locked": false
      },
      {
        "src": 19,
        "dst": 9,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 19,
        "dst": 10,
        "weight": -0.1167,
        "locked": false
      },
      {
        "src": 19,
        "dst": 11,
        "weight": 0.357,
        "locked": false
      },
      {
        "src": 19,
        "dst": 12,
        "weight": 0.0979,
        "locked": false
      },
      {
        "src": 19,
        "dst": 13,
        "weight": 0.1058,
        "locked": false
      },
      {
        "src": 19,
        "dst": 14,
        "weight": -0.0017,
        "locked": false
      },
      {
        "src": 19,
        "dst": 15,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 19,
        "dst": 16,
        "weight": -0.0753,
        "locked": false
      },
      {
        "src": 19,
        "dst": 18,
        "weight": 0.2513,
        "locked": false
      },
      {
        "src": 19,
        "dst": 19,
        "weight": 0.4844,
        "locked": false
      },
      {
        "src": 19,
        "dst": 21,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 19,
        "dst": 22,
        "weight": 0.3938,
        "locked": false
      },
      {
        "src": 19,
        "dst": 23,
        "weight": 0.0493,
        "locked": false
      },
      {
        "src": 20,
        "dst": 0,
        "weight": 0.2958,
        "locked": false
      },
      {
        "src": 20,
        "dst": 1,
        "weight": 0.2509,
        "locked": true
      },
      {
        "src": 20,
        "dst": 2,
        "weight": 0.1335,
        "locked": false
      },
      {
        "src": 20,
        "dst": 3,
        "weight": -0.2611,
        "locked": false
      },
      {
        "src": 20,
        "dst": 4,
        "weight": 0.0083,
        "locked": false
      },
      {
        "src": 20,
        "dst": 5,
        "weight": -0.6056,
        "locked": false
      },
      {
        "src": 20,
        "dst": 6,
        "weight": -0.3071,
        "locked": false
      },
      {
        "src": 20,
        "dst": 7,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 20,
        "dst": 8,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 20,
        "dst": 10,
        "weight": 0.2296,
        "locked": false
      },
      {
        "src": 20,
        "dst": 11,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 20,
        "dst": 12,
        "weight": 0.6985,
        "locked": false
      },
      {
        "src": 20,
        "dst": 13,
        "weight": -0.6212,
        "locked": false
      },
      {
        "src": 20,
        "dst": 14,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 20,
        "dst": 15,
        "weight": 0.1889,
        "locked": false
      },
      {
        "src": 20,
        "dst": 16,
        "weight": -0.0423,
        "locked": false
      },
      {
        "src": 20,
        "dst": 19,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 20,
        "dst": 20,
        "weight": 0.2314,
        "locked": false
      },
      {
        "src": 20,
        "dst": 22,
        "weight": -0.7048,
        "locked": false
      },
      {
        "src": 20,
        "dst": 23,
        "weight": 0.1438,
        "locked": false
      },
      {
        "src": 21,
        "dst": 0,
        "weight": 0.1134,
        "locked": false
      },
      {
        "src": 21,
        "dst": 1,
        "weight": -0.2685,
        "locked": false
      },
      {
        "src": 21,
        "dst": 3,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 21,
        "dst": 4,
        "weight": 0.1359,
        "locked": false
      },
      {
        "src": 21,
        "dst": 5,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 21,
        "dst": 6,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 21,
        "dst": 8,
        "weight": -0.1594,
        "locked": false
      },
      {
        "src": 21,
        "dst": 9,
        "weight": 0.0557,
        "locked": false
      },
      {
        "src": 21,
        "dst": 10,
        "weight": 0.0,
        "locked": false
      },
      {
        "src": 21,
        "dst": 11,
        "weight": 0.5227,
        "locked": false
      },
      {
        "src": 21,
        "dst": 12,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 21,
        "dst": 13,
        "weight": -0.39,
        "locked": false
      },
      {
        "src": 21,
        "dst": 14,
        "weight": -0.3274,
        "locked": false
      },
      {
        "src": 21,
        "dst": 18,
        "weight": 0.309,
        "locked": false
      },
      {
        "src": 21,
        "dst": 21,
        "weight": -0.0481,
        "locked": false
      },
      {
        "src": 21,
        "dst": 23,
        "weight": 0.4348,
        "locked": false
      },
      {
        "src": 22,
        "dst": 0,
        "weight": 0.0942,
        "locked": false
      },
      {
        "src": 22,
        "dst": 3,
        "weight": -0.0,
        "locked": false
      },
      {
        "src": 22,
        "dst": 4,
        "weight": 0.0422,
        "locked": false
      },
      {
        "src": 22,
        "dst": 5,
        "weight": 0.2661,
        "locked": false
      }
    ]
  },
  "curve": [
    {
      "step": 45,
      "phase": "task_0",
      "sealed_accs": {
        "0": 0.86444
      },
      "mean_sealed_acc": 0.86444,
      "params": 2386,
      "memory_floats": 1280
    },
    {
      "step": 90,
      "phase": "task_1",
      "sealed_accs": {
        "0": 0.33111,
        "1": 0.90444
      },
      "mean_sealed_acc": 0.61778,
      "params": 3947,
      "memory_floats": 1280
    },
    {
      "step": 135,
      "phase": "task_2",
      "sealed_accs": {
        "0": 0.26444,
        "1": 0.81333,
        "2": 0.36889
      },
      "mean_sealed_acc": 0.48222,
      "params": 5508,
      "memory_floats": 1280
    },
    {
      "step": 135,
      "phase": "post_damage_immediate",
      "sealed_accs": {
        "0": 0.20667,
        "1": 0.54889,
        "2": 0.20222
      },
      "mean_sealed_acc": 0.31926,
      "params": 5508,
      "memory_floats": 1280
    },
    {
      "step": 165,
      "phase": "final_recovered",
      "sealed_accs": {
        "0": 0.25778,
        "1": 0.77556,
        "2": 0.54444
      },
      "mean_sealed_acc": 0.52593,
      "params": 5508,
      "memory_floats": 1280
    }
  ]
};
