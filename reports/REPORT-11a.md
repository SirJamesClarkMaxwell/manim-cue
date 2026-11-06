# Raport 11a — usunięcie Qt

Data: 2026-11-06. Gałąź `f11a-qt-removal`, worktree `D:/Programming/Python/manim/manim-cue-11a`.
Przeczytano `CLAUDE.md`, D50/D51 oraz całą fazę 11 w `PLAN.md`.
Bez commitów, stash, reset, checkout, zmian `.venv` i instalacji pakietów.

## Klasyfikacja testów

Pierwszą tabelę zapisano o 01:00, przed usuwaniem kodu. Klasyfikację szczegółową zapisano
przed usunięciem Qt o 01:08. Tabela obejmuje również funkcje bez GUI z plików mieszanych,
aby było widać, że zachowano modele i protokół. Numery wierszy odnoszą się do wersji wejściowej.
Trzy testy usuwanego skryptu pomiarowego oraz wariant pomocy CLI dopisano przy kontroli kompletności
(tę lukę pierwszej inwentaryzacji wykryto po usunięciu pliku; ich treść przeczytano wcześniej).
Pokrycie częściowe jest oznaczone wprost i nie oznacza dokładnego odpowiednika.
`tests/slides/test_player.py` zawierał wyłącznie TODO, bez funkcji testowych.

| Funkcja testu | Los |
|---|---|
| `tests/test_clip_layers.py::test_v2_layer_without_kind_reads_as_live` (pierwotny wiersz 65) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_mixed_layers_survive_slide_pipeline` (pierwotny wiersz 81) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_invalid_layers_are_rejected` (pierwotny wiersz 118) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_keyframes_and_rates_are_validated` (pierwotny wiersz 123) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_rect_at_interpolates_and_clamps` (pierwotny wiersz 140) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_slide_file_from_other_cwd` (pierwotny wiersz 150) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_durations_equal_unequal_and_exempt` (pierwotny wiersz 170) | zostaje (model / walidacja / interpolacja) |
| `tests/test_clip_layers.py::test_mixed_layers_compose_in_list_order` (pierwotny wiersz 214) | przeniesiony do `tests/test_imgui_composition.py::test_render_pixels_straight_alpha_and_clip[ordered]` |
| `tests/test_clip_layers.py::test_motion_follows_clock_pause_and_replay` (pierwotny wiersz 263) | usunięty, bo odpowiednik `tests/test_imgui_navigation.py::test_paused_static_and_clock` |
| `tests/test_clip_layers.py::test_group_starts_together_after_first_frames` (pierwotny wiersz 301) | przeniesiony do `tests/test_imgui_migration.py::test_three_file_sources_start_within_fifty_ms_and_pause` |
| `tests/test_clip_layers.py::test_restored_base_frame_does_not_release_barrier` (pierwotny wiersz 346) | usunięty, bo odpowiednik `tests/test_imgui_composition.py::test_previous_image_held_until_new_entry_ready` |
| `tests/test_clip_layers.py::test_broken_clip_does_not_block_group` (pierwotny wiersz 368) | przeniesiony do `tests/test_imgui_migration.py::test_broken_clip_thumbnail_does_not_block_other_sources` |
| `tests/test_clip_layers.py::test_pause_during_preparation_is_kept` (pierwotny wiersz 384) | usunięty, bo odpowiednik `tests/test_imgui_navigation.py::test_preparing_next_pause_replay_and_stale` |
| `tests/test_clip_layers.py::test_replay_in_pause_resumes_for_both_base_kinds` (pierwotny wiersz 408) | usunięty, bo odpowiednik `tests/test_imgui_navigation.py::test_preparing_next_pause_replay_and_stale` |
| `tests/test_clip_layers.py::test_next_on_static_loop_slide_advances` (pierwotny wiersz 429) | usunięty, bo odpowiednik `tests/test_imgui_navigation.py::test_loop_exit` |
| `tests/test_clip_layers.py::test_active_border_follows_moving_live_layer` (pierwotny wiersz 442) | przeniesiony do `tests/test_imgui_composition.py::test_border_roles_motion_none_and_small_container` |
| `tests/test_clip_layers.py::test_reverse_shows_clip_end_frame_in_final_rect` (pierwotny wiersz 464) | usunięty, bo odpowiednik `tests/test_imgui_cli.py::test_reverse_freezes_clip_at_end_thumbnail_and_final_rect` |
| `tests/test_frame_buffer.py::test_no_torn_synthetic_frames` (pierwotny wiersz 40) | zostaje |
| `tests/test_frame_buffer.py::test_reader_owns_pixels` (pierwotny wiersz 67) | zostaje |
| `tests/test_frame_buffer.py::test_orientation_and_pixel_bounds` (pierwotny wiersz 77) | zostaje |
| `tests/test_frame_buffer.py::test_worker_dies_holding_lock` (pierwotny wiersz 86) | zostaje |
| `tests/test_frame_buffer.py::test_corrupt_header` (pierwotny wiersz 109) | zostaje |
| `tests/test_frame_buffer.py::test_empty_and_invalid_payload` (pierwotny wiersz 116) | zostaje |
| `tests/test_imgui_input.py::test_gesture_matrix` (pierwotny wiersz 49) | zostaje (wyłącznie adapter ImGui, bez fixture Qt) |
| `tests/test_imgui_input.py::test_gesture_focus_capture_cancel` (pierwotny wiersz 78) | zostaje |
| `tests/test_imgui_input.py::test_dpi_fps_invariant_and_zero_container` (pierwotny wiersz 103) | zostaje |
| `tests/test_imgui_input.py::test_focus_cancels_navigation_already_waiting_after_ack` (pierwotny wiersz 115) | zostaje |
| `tests/test_imgui_input.py::test_actions` (pierwotny wiersz 128) | zostaje |
| `tests/test_imgui_input.py::test_live_priority_and_repeat` (pierwotny wiersz 140) | zostaje |
| `tests/test_imgui_input.py::test_plus_asterisk_modifiers` (pierwotny wiersz 150) | zostaje |
| `tests/test_imgui_input.py::test_custom_live_bindings_and_focus_both_windows` (pierwotny wiersz 167) | zostaje |
| `tests/test_imgui_input.py::test_margin_blocks_and_view_normalization` (pierwotny wiersz 180) | zostaje |
| `tests/test_layers.py::test_upstream_json_reads_and_saves_current_version` (pierwotny wiersz 43) | zostaje |
| `tests/test_layers.py::test_newer_version_is_rejected` (pierwotny wiersz 54) | zostaje |
| `tests/test_layers.py::test_layer_rect_outside_frame_is_rejected` (pierwotny wiersz 68) | zostaje |
| `tests/test_layers.py::test_layer_size_has_at_least_one_pixel` (pierwotny wiersz 73) | zostaje |
| `tests/test_layers.py::test_layer_paths_resolve_relative_to_json_from_other_cwd` (pierwotny wiersz 78) | zostaje |
| `tests/test_layers.py::test_converters_and_copy_reject_live_layers` (pierwotny wiersz 122) | zostaje |
| `tests/test_layers.py::test_composition_draws_thumbnail_in_layer_rect` (pierwotny wiersz 171) | usunięty, bo odpowiednik `tests/test_imgui_sources.py::test_thumbnail_composition` |
| `tests/test_layers.py::test_set_layer_image_keeps_rect` (pierwotny wiersz 191) | usunięty, bo odpowiednik `tests/test_imgui_composition.py::test_composition_geometry_alpha_border_hit_margin` |
| `tests/test_layers.py::test_player_info_shares_composition_and_previews_layers` (pierwotny wiersz 206) | usunięty, bo odpowiednik `tests/test_imgui_info.py::test_hidden_preview_no_decoders_and_independent_motion` |
| `tests/test_layers.py::test_player_switches_resolution_between_presentations` (pierwotny wiersz 219) | usunięty, bo odpowiednik `tests/test_imgui_navigation.py::test_start_at_zero_negative_resolution_and_preview` |
| `tests/test_layers.py::test_frame_changed_reuses_only_valid_previous_frame` (pierwotny wiersz 232) | usunięty, bo odpowiednik `tests/test_imgui_composition.py::test_previous_image_held_until_new_entry_ready` |
| `tests/test_layers.py::test_hide_mouse_reaches_view` (pierwotny wiersz 249) | usunięty, bo odpowiednik `tests/test_imgui_windows_gate.py::test_cursor_and_backend` |
| `tests/test_layers.py::test_render_ce_writes_layer_thumbnail_and_caches_it` (pierwotny wiersz 311) | zostaje |
| `tests/test_layers.py::test_render_gl_writes_layer_thumbnail` (pierwotny wiersz 323) | zostaje |
| `tests/test_layers.py::test_render_fails_when_layer_scene_raises` (pierwotny wiersz 330) | zostaje |
| `tests/test_layers.py::test_capture_times_out_on_slow_build_and_reaps_worker` (pierwotny wiersz 338) | zostaje |
| `tests/test_live_ce.py::test_sequence_start_end_empty` (pierwotny wiersz 31) | zostaje |
| `tests/test_live_ce.py::test_graph_back_named_cue_and_exact_pixels` (pierwotny wiersz 47) | zostaje |
| `tests/test_live_ce.py::test_wait_matrix` (pierwotny wiersz 65) | zostaje |
| `tests/test_live_ce.py::test_wait_and_skip_rejected` (pierwotny wiersz 76) | zostaje |
| `tests/test_live_ce.py::test_d10_time_and_independent_updater` (pierwotny wiersz 83) | zostaje |
| `tests/test_live_ce.py::test_shutdown_skips_callable_tail` (pierwotny wiersz 92) | zostaje |
| `tests/test_live_ce.py::test_unknown_entry_and_view_do_not_interrupt` (pierwotny wiersz 104) | zostaje |
| `tests/test_live_ce.py::test_boundary_timeout_ce` (pierwotny wiersz 115) | zostaje |
| `tests/test_live_ce.py::test_alpha_letterbox_qt_and_thumbnail` (pierwotny wiersz 127) | przeniesiony do `tests/test_live_ce.py::test_alpha_letterbox_and_thumbnail` (Pillow zamiast Qt; te same piksele CE) |
| `tests/test_live_ce.py::test_engine_format_and_run_identity` (pierwotny wiersz 156) | zostaje |
| `tests/test_live_ce.py::test_no_movie_hash_and_config_after_import` (pierwotny wiersz 180) | zostaje |
| `tests/test_live_ce.py::test_lifecycle_cleanup_once_preserves_error` (pierwotny wiersz 223) | zostaje |
| `tests/test_live_ce.py::test_wrong_class_and_construct_diagnosis` (pierwotny wiersz 271) | zostaje |
| `tests/test_live_ce.py::test_shutdown_during_blocking_import` (pierwotny wiersz 280) | zostaje |
| `tests/test_live_ce.py::test_wait_interrupt_finishes_remaining_plays` (pierwotny wiersz 292) | zostaje |
| `tests/test_live_ce.py::test_twenty_restarts_and_stop_during_build` (pierwotny wiersz 303) | zostaje |
| `tests/test_live_ce.py::test_tcp_utf8_split_multi_reconnect_and_boundary` (pierwotny wiersz 320) | zostaje |
| `tests/test_live_ce.py::test_circle_and_asymmetric_letterbox_coordinates` (pierwotny wiersz 351) | zostaje |
| `tests/test_live_ce.py::test_live_clock_skips_deadlines_without_dt_drift` (pierwotny wiersz 383) | zostaje |
| `tests/test_live_ce.py::test_thumbnail_cache_engine_fps_opacity_and_pixels` (pierwotny wiersz 406) | zostaje; kompozycja RGBA przez Pillow, renderer ImGui w `tests/test_imgui_composition.py::test_render_pixels_straight_alpha_and_clip` |
| `tests/test_live_ce.py::test_both_engines_named_cue_does_not_shadow_sequence_history` (pierwotny wiersz 449) | zostaje |
| `tests/test_live_ce.py::test_snapshot_history_limit_and_transform_child_alignment` (pierwotny wiersz 470) | zostaje |
| `tests/test_live_ce_player.py::test_ce_persistent_pid_image_remap_and_focus` (pierwotny wiersz 30) | przeniesiony do `tests/test_imgui_migration.py::test_persistent_remap_pid_image_and_focus` |
| `tests/test_live_ce_player.py::test_ce_sessions_not_reclaimed` (pierwotny wiersz 35) | przeniesiony do `tests/test_imgui_migration.py::test_sessions_not_reclaimed` |
| `tests/test_live_ce_player.py::test_ce_entry_navigation` (pierwotny wiersz 53) | przeniesiony do `tests/test_imgui_migration.py::test_entry_cue_navigation_real_process` |
| `tests/test_live_ce_player.py::test_ce_barrier_pause_timeout` (pierwotny wiersz 57) | usunięty, bo odpowiednik `tests/test_imgui_live.py::test_pause_prepares_without_enter_and_shutdown` |
| `tests/test_live_ce_player.py::test_ce_entry_first_actual_start` (pierwotny wiersz 61) | przeniesiony do `tests/test_imgui_migration.py::test_first_actual_start_sends_cue_once` |
| `tests/test_live_ce_player.py::test_ce_presentation_isolation` (pierwotny wiersz 65) | przeniesiony do `tests/test_imgui_migration.py::test_presentation_isolation_and_boundaries` |
| `tests/test_live_ce_player.py::test_ce_retained_alpha_over_new_base` (pierwotny wiersz 69) | przeniesiony do `tests/test_imgui_migration.py::test_retained_alpha_remixes_after_index_and_base_change` (CE/GL, rzeczywiste tekstury i FBO) |
| `tests/test_live_ce_player.py::test_two_ce_and_gl_animate_and_close` (pierwotny wiersz 79) | przeniesiony do `tests/test_imgui_migration.py::test_three_mixed_workers_animate_retain_and_close` |
| `tests/test_live_ce_player.py::test_qt_file_first_deck_pool_poll_shutdown` (pierwotny wiersz 149) | przeniesiony do `tests/test_imgui_migration.py::test_file_first_deck_pool_shutdown` |
| `tests/test_live_checkpoint.py::test_player_previous_reverse_replay_pixels_and_branch` (pierwotny wiersz 84) | przeniesiony do `tests/test_imgui_migration.py::test_multiple_previous_branch_reverse_replay_and_no_cue` |
| `tests/test_live_checkpoint.py::test_replay_pause_reserves_keyboard_and_view` (pierwotny wiersz 124) | przeniesiony do `tests/test_imgui_migration.py::test_checkpoint_pause_replay_reserves_keyboard_and_view` |
| `tests/test_live_checkpoint.py::test_rapid_twenty_roundtrips_keep_current_boundary` (pierwotny wiersz 161) | przeniesiony do `tests/test_imgui_migration.py::test_rapid_twenty_roundtrips_keep_session_and_uploaded_image` |
| `tests/test_live_checkpoint.py::test_ready_without_entry_cue_does_not_claim_waiting_cue` (pierwotny wiersz 177) | przeniesiony do `tests/test_imgui_migration.py::test_ready_without_cue_does_not_claim_waiting_cue` |
| `tests/test_live_checkpoint.py::test_multiple_previous_new_branch_replay_reverse_and_no_cue` (pierwotny wiersz 197) | przeniesiony do `tests/test_imgui_migration.py::test_multiple_previous_branch_reverse_replay_and_no_cue` |
| `tests/test_live_checkpoint.py::test_player_fallback_preserves_image_status_and_generation` (pierwotny wiersz 242) | przeniesiony do `tests/test_imgui_migration.py::test_degradation_preserves_uploaded_image_and_liveness` |
| `tests/test_live_checkpoint.py::test_shutdown_during_restore_reaps_worker_and_shm` (pierwotny wiersz 276) | przeniesiony do `tests/test_imgui_migration.py::test_shutdown_during_restore_releases_socket_and_shm` |
| `tests/test_live_checkpoint.py::test_video_and_clip_replay_prime_beginning_behind_restore` (pierwotny wiersz 290) | przeniesiony do `tests/test_imgui_migration.py::test_file_first_frames_wait_behind_restore` |
| `tests/test_live_checkpoint.py::test_automatic_callback_from_reverse_preserves_live` (pierwotny wiersz 325) | przeniesiony do `tests/test_imgui_migration.py::test_reverse_callback_preserves_live_without_new_cue` |
| `tests/test_live_checkpoint.py::test_checkpoint_graph_updater_identity_and_repeat` (pierwotny wiersz 346) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_checkpoint_memory_100_entries_history_sharing_and_preallocation` (pierwotny wiersz 372) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_snapshot_working_copy_peak_fits_reserved_graph` (pierwotny wiersz 420) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_snapshot_retained_removed_originals_reserve_before_copy` (pierwotny wiersz 478) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_history_status_without_frame_stale_operation_and_fallback` (pierwotny wiersz 515) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_protocol_validation_fifo_stale_generation_duplicates_and_invalidated_entry` (pierwotny wiersz 543) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_partial_restore_failure_is_fatal_and_protects_target` (pierwotny wiersz 582) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_wire_checkpoint_restores_cursor_and_full_manual_history` (pierwotny wiersz 650) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_wire_graph_topology_styles_and_updater_references` (pierwotny wiersz 679) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_wire_gl_camera_checkpoint_restore_reset` (pierwotny wiersz 698) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_wire_reservation_unknown_cue_stale_generation_drop_and_disconnect` (pierwotny wiersz 721) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_state_command_finishes_callable_and_loop_iteration` (pierwotny wiersz 758) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_checkpoint_boundary_waits_for_ack_before_restore` (pierwotny wiersz 782) | zostaje (backend / protokół bez GUI) |
| `tests/test_live_checkpoint.py::test_thirty_restore_trials_boundary_latency_and_gui_poll` (pierwotny wiersz 814) | przeniesiony do `tests/test_imgui_migration.py::test_thirty_restore_trials_upload_and_gui_poll` |
| `tests/test_live_layers.py::test_entering_slide_replaces_thumbnail_with_first_frame` (pierwotny wiersz 188) | usunięty, bo odpowiednik `tests/test_imgui_live_checkpoint.py::test_real_checkpoint_first_image_and_ack` |
| `tests/test_live_layers.py::test_leaving_slide_reaps_process_and_reentry_is_fresh` (pierwotny wiersz 195) | przeniesiony do `tests/test_imgui_migration.py::test_nonpersistent_reentry_has_fresh_session_image_and_cleanup` |
| `tests/test_live_layers.py::test_quick_leave_and_return_keeps_sessions_apart` (pierwotny wiersz 215) | przeniesiony do `tests/test_imgui_migration.py::test_nonpersistent_reentry_has_fresh_session_image_and_cleanup` |
| `tests/test_live_layers.py::test_click_routes_arrows_to_layer_and_esc_returns_them` (pierwotny wiersz 227) | usunięty, bo odpowiednik `tests/test_imgui_input.py::test_live_priority_and_repeat` |
| `tests/test_live_layers.py::test_click_outside_layer_releases` (pierwotny wiersz 249) | usunięty, bo odpowiednik `tests/test_imgui_input.py::test_margin_blocks_and_view_normalization` |
| `tests/test_live_layers.py::test_keys_before_ready_are_consumed_not_queued` (pierwotny wiersz 259) | przeniesiony do `tests/test_imgui_migration.py::test_ready_and_repeat_input_consumed_without_queued_cue` |
| `tests/test_live_layers.py::test_autorepeat_is_not_sent` (pierwotny wiersz 273) | usunięty, bo odpowiednik `tests/test_imgui_input.py::test_live_priority_and_repeat` |
| `tests/test_live_layers.py::test_cue_error_marks_layer_and_returns_keys` (pierwotny wiersz 287) | przeniesiony do `tests/test_imgui_migration.py::test_worker_error_keeps_player_alive_releases_focus` |
| `tests/test_live_layers.py::test_build_error_before_ready_is_reported` (pierwotny wiersz 307) | usunięty, bo odpowiednik `tests/test_live_session.py::test_build_and_cue_errors` |
| `tests/test_live_layers.py::test_application_deactivation_releases_layer` (pierwotny wiersz 318) | usunięty, bo odpowiednik `tests/test_imgui_input.py::test_custom_live_bindings_and_focus_both_windows` |
| `tests/test_live_layers.py::test_view_navigation_changes_and_resets_camera` (pierwotny wiersz 329) | przeniesiony do `tests/test_imgui_migration.py::test_live_gestures_change_uploaded_pixels_reset_and_sequence_barrier` |
| `tests/test_live_layers.py::test_gui_path_keeps_up_with_live_frames` (pierwotny wiersz 356) | przeniesiony do `tests/test_imgui_migration.py::test_live_received_and_uploaded_throughput` |
| `tests/test_live_layers.py::test_view_after_sequence_end_does_not_break_barrier` (pierwotny wiersz 381) | przeniesiony do `tests/test_imgui_migration.py::test_live_gestures_change_uploaded_pixels_reset_and_sequence_barrier` |
| `tests/test_live_layers.py::test_slide_change_with_failed_and_active_layers` (pierwotny wiersz 412) | przeniesiony do `tests/test_imgui_migration.py::test_worker_error_keeps_player_alive_releases_focus` |
| `tests/test_live_layers.py::test_qt_gesture_focus_capture_cancel_reserved_ce_noop` (pierwotny wiersz 426) | usunięty, bo odpowiednik `tests/test_imgui_input.py::test_gesture_focus_capture_cancel; tests/test_imgui_input.py::test_margin_blocks_and_view_normalization` |
| `tests/test_live_layers.py::test_qt_wheel_angle_pixel_delta_and_pointer_signal` (pierwotny wiersz 465) | przeniesiony do (pokrycie częściowe) `tests/test_imgui_input.py::test_gesture_matrix (częściowe: wejście GLFW, brak zdarzeń usuniętego adaptera)` |
| `tests/test_live_layers.py::test_qt_event_loss_cancels_capture` (pierwotny wiersz 517) | usunięty, bo odpowiednik `tests/test_imgui_input.py::test_gesture_focus_capture_cancel` |
| `tests/test_live_session.py::test_unknown_command_does_not_interrupt` (pierwotny wiersz 34) | zostaje |
| `tests/test_live_session.py::test_wait_and_loop_shutdown` (pierwotny wiersz 56) | zostaje |
| `tests/test_live_session.py::test_stop_during_build` (pierwotny wiersz 69) | zostaje |
| `tests/test_live_session.py::test_restart_uses_fresh_resources` (pierwotny wiersz 81) | zostaje |
| `tests/test_live_session.py::test_boundary_timeout` (pierwotny wiersz 97) | zostaje |
| `tests/test_live_session.py::test_boundary_is_preserved_before_queued_cue` (pierwotny wiersz 111) | zostaje |
| `tests/test_live_session.py::test_backend_import_uses_clean_argv_and_no_movie_output` (pierwotny wiersz 136) | zostaje |
| `tests/test_live_session.py::test_spawn_from_console_entrypoint` (pierwotny wiersz 178) | zostaje |
| `tests/test_live_session.py::test_clock_skips_missed_deadlines` (pierwotny wiersz 245) | zostaje |
| `tests/test_live_session.py::test_wait_stop_condition_without_rendering` (pierwotny wiersz 271) | zostaje |
| `tests/test_live_session.py::test_stop_during_import` (pierwotny wiersz 293) | zostaje |
| `tests/test_live_session.py::test_invalid_spec_does_not_allocate` (pierwotny wiersz 304) | zostaje |
| `tests/test_live_session.py::test_build_and_cue_errors` (pierwotny wiersz 313) | zostaje |
| `tests/test_live_session.py::test_qt_receiver_uses_public_session_api` (pierwotny wiersz 329) | usunięty, bo odpowiednik `tests/test_imgui_live_checkpoint.py::test_real_checkpoint_first_image_and_ack` |
| `tests/test_live_session.py::test_static_wait_does_not_publish_interior_frames` (pierwotny wiersz 350) | zostaje |
| `tests/test_live_session.py::test_worker_error_takes_precedence_over_transport_error` (pierwotny wiersz 361) | zostaje |
| `tests/test_live_session.py::test_final_worker_diagnosis_is_drained_after_exit` (pierwotny wiersz 370) | zostaje |
| `tests/test_notes_overlay.py::test_round_trip` (pierwotny wiersz 18) | zostaje |
| `tests/test_notes_overlay.py::test_parse_errors_and_duplicate` (pierwotny wiersz 26) | zostaje |
| `tests/test_notes_overlay.py::test_suspension_and_acknowledge` (pierwotny wiersz 48) | zostaje |
| `tests/test_notes_overlay.py::test_out_of_range_literal_and_normalization` (pierwotny wiersz 57) | zostaje |
| `tests/test_notes_overlay.py::test_conflict_empty_and_remove` (pierwotny wiersz 68) | zostaje |
| `tests/test_notes_overlay.py::test_bom_utf8_and_atomic_failure` (pierwotny wiersz 75) | zostaje |
| `tests/test_notes_overlay.py::test_read_modify_write` (pierwotny wiersz 100) | zostaje |
| `tests/test_notes_overlay.py::test_rescue_buffers_collision_and_fallback` (pierwotny wiersz 115) | zostaje |
| `tests/test_notes_overlay.py::test_present_configs_and_manifest` (pierwotny wiersz 157) | zostaje |
| `tests/test_notes_overlay.py::test_present_both_players` (pierwotny wiersz 195) | zostaje jako `tests/test_notes_overlay.py::test_present_overlay` (ImGui) |
| `tests/test_notes_overlay.py::test_invalid_marker` (pierwotny wiersz 271) | zostaje |
| `tests/test_notes_overlay.py::test_acknowledge_changes_only_header` (pierwotny wiersz 276) | zostaje |
| `tests/test_notes_overlay.py::test_rescue_gettempdir_failure` (pierwotny wiersz 286) | zostaje |
| `tests/test_notes_overlay.py::test_raw_last_section_without_newline` (pierwotny wiersz 293) | zostaje |
| `tests/test_notes_overlay.py::test_canonical_path_keeps_scene_case` (pierwotny wiersz 307) | zostaje |
| `tests/test_persistent_live.py::test_model_roundtrip_legacy_and_runs` (pierwotny wiersz 53) | zostaje |
| `tests/test_persistent_live.py::test_inconsistent_run_from_file` (pierwotny wiersz 82) | zostaje |
| `tests/test_persistent_live.py::test_persistent_pid_image_remap_and_focus` (pierwotny wiersz 138) | przeniesiony do `tests/test_imgui_migration.py::test_persistent_remap_pid_image_and_focus` |
| `tests/test_persistent_live.py::test_sessions_not_reclaimed` (pierwotny wiersz 173) | przeniesiony do `tests/test_imgui_migration.py::test_sessions_not_reclaimed` |
| `tests/test_persistent_live.py::test_entry_cue_navigation_callbacks` (pierwotny wiersz 205) | przeniesiony do `tests/test_imgui_migration.py::test_entry_cue_navigation_real_process` |
| `tests/test_persistent_live.py::test_live_only_static_barrier_pause_and_timeout` (pierwotny wiersz 242) | usunięty, bo odpowiednik `tests/test_imgui_live.py::test_timeout_degrades_and_does_not_block_files; tests/test_imgui_migration.py::test_first_actual_start_sends_cue_once` |
| `tests/test_persistent_live.py::test_entry_waits_until_first_actual_start` (pierwotny wiersz 262) | przeniesiony do `tests/test_imgui_migration.py::test_first_actual_start_sends_cue_once` |
| `tests/test_persistent_live.py::test_three_scene_one_click_ten_trials` (pierwotny wiersz 280) | przeniesiony do `tests/test_imgui_migration.py::test_ten_common_starts_base_clip_live` |
| `tests/test_persistent_live.py::test_preparation_pins_first_frames` (pierwotny wiersz 304) | usunięty, bo odpowiednik `tests/test_imgui_migration.py::test_file_first_frames_wait_behind_restore` |
| `tests/test_persistent_live.py::test_navigation_boundaries_and_presentation_isolation` (pierwotny wiersz 334) | przeniesiony do `tests/test_imgui_migration.py::test_presentation_isolation_and_boundaries` |
| `tests/test_player_keys.py::test_qt_keys_match_qt` (pierwotny wiersz 13) | przeniesiony do `tests/test_player_keys.py::test_key_names_and_unknown_validation` (stałe D50, bez importu Qt) |
| `tests/test_player_keys.py::test_default_bindings_map` (pierwotny wiersz 24) | zostaje |
| `tests/test_player_keys.py::test_mapped_names_exist_in_imgui` (pierwotny wiersz 45) | zostaje |
| `tests/test_player_keys.py::test_unknown_code_raises_with_hex` (pierwotny wiersz 51) | zostaje |
| `tests/test_player_keys.py::test_unmapped_known_name_is_in_message` (pierwotny wiersz 57) | zostaje |
| `tests/test_player_keys.py::test_import_does_not_load_qt` (pierwotny wiersz 66) | zostaje |
| `tests/test_player_keys.py::test_config_without_qt_and_numeric_toml` (pierwotny wiersz 78) | zostaje |
| `tests/test_player_keys.py::test_bindings_custom_unknown` (pierwotny wiersz 93) | zostaje |
| `tests/test_presenter_state.py::test_clip_aspect_all_representations_and_container` (pierwotny wiersz 21) | usunięty, bo odpowiednik `tests/test_imgui_composition.py::test_composition_geometry_alpha_border_hit_margin` |
| `tests/test_presenter_state.py::test_placeholder_new_frame_error_timeout_and_stale_entry` (pierwotny wiersz 61) | usunięty, bo odpowiednik `tests/test_imgui_navigation.py::test_preparing_next_pause_replay_and_stale` |
| `tests/test_presenter_state.py::test_state_overlay_shared_text_and_navigation` (pierwotny wiersz 99) | usunięty, bo odpowiednik `tests/test_imgui_info.py::test_info_and_s_snapshot_retains_degradation_and_elapsed` |
| `tests/test_presenter_state.py::test_state_key_effective_defaults_and_merge` (pierwotny wiersz 133) | zostaje |
| `tests/test_presenter_state.py::test_narrow_live_thumbnail_geometry_and_view_reset` (pierwotny wiersz 145) | zostaje (backend bez qapp) |
| `tests/test_presenter_state.py::test_demo_repeated_cue_has_same_end_and_real_animation` (pierwotny wiersz 187) | zostaje (backend bez qapp) |
| `tests/test_presenter_state.py::test_state_preparing_pause_timeout_and_focus` (pierwotny wiersz 237) | przeniesiony do `tests/test_imgui_migration.py::test_presenter_preparing_pause_timeout_and_focus` |
| `tests/test_presenter_state.py::test_video_letterbox_margin_is_transparent_after_decode` (pierwotny wiersz 278) | usunięty, bo odpowiednik `tests/test_imgui_composition.py::test_render_pixels_straight_alpha_and_clip[decoded]` |
| `tests/test_preview_alpha_border.py::test_opacity_and_border_validation` (pierwotny wiersz 36) | zostaje |
| `tests/test_preview_alpha_border.py::test_models_without_qt_and_roundtrip` (pierwotny wiersz 46) | zostaje |
| `tests/test_preview_alpha_border.py::test_gl_background_bars_and_composition` (pierwotny wiersz 83) | zostaje; kompozycja RGBA przez Pillow, renderer ImGui w `tests/test_imgui_composition.py::test_render_pixels_straight_alpha_and_clip` |
| `tests/test_preview_alpha_border.py::test_thumbnail_cache_tracks_opacity` (pierwotny wiersz 105) | zostaje |
| `tests/test_preview_alpha_border.py::test_border_roles_motion_none_and_small_container` (pierwotny wiersz 121) | przeniesiony do `tests/test_imgui_composition.py::test_border_roles_motion_none_and_small_container` |
| `tests/test_preview_alpha_border.py::test_preview_video_pixels_rates_cleanup_and_reverse` (pierwotny wiersz 169) | przeniesiony do `tests/test_imgui_migration.py::test_preview_real_pixels_rates_reset_reverse_and_hidden` (częściowe: bez wymuszenia błędu po rozpoczęciu podglądu; awarie źródła osobno w `tests/test_imgui_sources.py::test_invalid_file_error`) |
| `tests/test_preview_alpha_border.py::test_retained_alpha_remixes_after_index_and_base_change` (pierwotny wiersz 244) | przeniesiony do `tests/test_imgui_migration.py::test_retained_alpha_remixes_after_index_and_base_change` (CE/GL, rzeczywiste tekstury i FBO) |
| `tests/test_preview_alpha_border.py::test_preview_cross_presentation_resolution_and_hidden_info` (pierwotny wiersz 293) | usunięty, bo odpowiednik `tests/test_imgui_info.py::test_preview_target_resolution_normal_and_end; tests/test_imgui_info.py::test_hidden_preview_no_decoders_and_independent_motion` |
| `tests/slides/test_checkhealth.py::test_checkhealth` (pierwotny wiersz 28) | zostaje |
| `tests/slides/test_present.py::test_present` (pierwotny wiersz 27) | przeniesiony do `tests/test_imgui_migration.py::test_real_skip_all_exit_after_last_slide` |
| `tests/slides/test_present.py::test_present_unexisting_slide` (pierwotny wiersz 37) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_full_screen` (pierwotny wiersz 47) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_hide_mouse` (pierwotny wiersz 57) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_ignore_aspect_ratio` (pierwotny wiersz 67) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_start_at` (pierwotny wiersz 79) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_start_at_invalid` (pierwotny wiersz 89) | przeniesiony do `tests/test_imgui_cli.py::test_start_indices` |
| `tests/slides/test_present.py::test_present_start_at_scene_number` (pierwotny wiersz 108) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_start_at_slide_number` (pierwotny wiersz 120) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_set_screen` (pierwotny wiersz 132) | zostaje (CLI ImGui; opcje sprawdzone bez otwierania okna) |
| `tests/slides/test_present.py::test_present_set_invalid_screen` (pierwotny wiersz 143) | przeniesiony do `tests/test_imgui_cli.py::test_screens` |
| `tests/slides/test_qt_utils.py::test_qapp` (pierwotny wiersz 6) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_qt_utils.py::test_duplicated_qapp` (pierwotny wiersz 10) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::test_init` (pierwotny wiersz 81) | zostaje |
| `tests/slides/test_wizard.py::test_init_custom_path` (pierwotny wiersz 95) | zostaje |
| `tests/slides/test_wizard.py::test_init_path_exists` (pierwotny wiersz 112) | zostaje |
| `tests/slides/test_wizard.py::test_wizard` (pierwotny wiersz 138) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::test_wizard_closed_without_saving` (pierwotny wiersz 162) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::TestKeyInput::test_default_is_none` (pierwotny wiersz 19) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::TestKeyInput::test_send_key` (pierwotny wiersz 25) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::TestWizard::test_close_without_saving` (pierwotny wiersz 34) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::TestWizard::test_save_valid_config` (pierwotny wiersz 41) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/slides/test_wizard.py::TestWizard::test_save_invalid_config` (pierwotny wiersz 48) | usunięty: wyłącznie API usuwanego wizarda / aplikacji Qt (D50); konfigurację sprawdzają `tests/slides/test_wizard.py::test_init` i `tests/slides/test_config.py::TestKey::test_invalid_keys` |
| `tests/test_measure_clips.py::test_measure_clips_smoke` | usunięty wraz z pomiarem Qt (D50); pomiar ImGui: `tests/test_imgui_acceptance.py::test_d48_window_measurement` (częściowe: inna metodologia) |
| `tests/test_measure_clips.py::test_video_stamp_does_not_map_frame` | usunięty: pomocnik QVideoFrame usuwanego skryptu, brak takiego API w ImGui; własność RGBA: `tests/test_imgui_sources.py::test_image_reset_owned_rgba_and_eof` |
| `tests/test_measure_clips.py::test_timeout_after_live_process_already_exited` | usunięty wraz z procesem pomiarowym Qt; sprzątanie ImGui: `tests/test_imgui_sources.py::test_ready_decoder_hang_keeps_frame_and_nonblocking_control` (częściowe) |
| `tests/slides/test_main.py::test_help_subcommand` | zostaje, bez wariantu usuniętej komendy wizard; dodatkowo `test_help_without_wizard` |

## Migracja zaległości kontraktu

- 5g: `tests/test_imgui_migration.py` sprawdza rezerwację wejścia w pauzie/replay, 20 szybkich
  przejść, READY bez cue, wielokrotne previous i nową gałąź, reverse/replay i brak cue,
  cztery degradacje, zamknięcie podczas restore, klatki plików za barierą, callback po reverse
  oraz 30 restore z opóźnieniem granicy i czasem obsługi poll/read. Warianty CE Cairo i ManimGL.
- D33: prawdziwe procesy i tekstury GL, zachowanie PID i obrazu przy remapie, cztery powody
  nieprzejmowania sesji, dziewięć przyczyn nawigacji, cue przy pierwszym faktycznym starcie,
  dziesięć wspólnych startów z pomiarem bariery i zmian obrazu, izolacja prezentacji,
  dwa CE + GL oraz pula dla startowego slajdu bez live.
- Gesty: zmienione piksele tekstury i dokładny reset, sekwencja i kamera po końcu cue,
  ≥48 klatek/s osobno na odbiorze i udanym uploadzie do GL w stałym oknie 4 s.
- Stan prezentera: zachowano bez `qapp` dwa testy backendu w `test_presenter_state.py`;
  przezroczysty margines dekodowanego wideo sprawdzany przez draw data ImGui i odczyt FBO.
- CLI: rzeczywisty przebieg trzech dekodowanych klipów przez `present --skip-all
  --exit-after-last-slide`, App i tekstury GL, z domknięciem procesów. Warstwa okna zastąpiona
  pętlą testową; próbę natywnego okna wykonuje Claude.

Migracja wykryła różnice zachowania ImGui: odzyskiwalne błędy checkpointu zatrzymywały
worker oraz reverse pokazywał w Info następny slajd zamiast normalnego bieżącego.
Dodatkowo przy błędzie klipu brakowało jego miniatury zastępczej. Poprawiono te przypadki
w kontrolerze live i App; mają regresje z prawdziwymi procesami/mediami.

## Zmiany per plik

| Plik | Zmiana |
|---|---|
| `README.md` | ImGui jako jedyny player, brak opcji wyboru Qt, aktualne przykłady i brak audio. |
| `docs/api.md` | ImGui jako jedyny player, brak opcji wyboru Qt, aktualne przykłady i brak audio. |
| `examples/live_receiver.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `examples/measure_clips.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `examples/measure_live.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `examples/measure_player.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `pyproject.toml` | Usunięte zależności Qt i pytest-qt. |
| `scripts/setup.ps1` | Komunikat uruchomienia wskazuje ImGui; bez uruchamiania instalatora. |
| `scripts/setup.sh` | Komunikat uruchomienia wskazuje ImGui; bez uruchamiania instalatora. |
| `src/manimcue/clip_layers.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `src/manimcue/composition.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `src/manimcue/live_layers.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `src/manimcue/player/app.py` | Podgląd reverse pokazuje normalny bieżący slajd; błąd klipu daje miniaturę zastępczą bez blokowania grupy. |
| `src/manimcue/player/desktop.py` | Błąd indeksu prezentacji/slajdu jest po angielsku i zawiera błędną wartość. |
| `src/manimcue/player/live.py` | Odzyskiwalna degradacja zachowuje worker i obraz; fatalna nadal zatrzymuje proces. |
| `src/manimcue/slides/__main__.py` | Usunięta komenda wizard. |
| `src/manimcue/slides/checkhealth.py` | Usunięte wykrywanie wiązań Qt. |
| `src/manimcue/slides/config.py` | key_id korzysta wyłącznie z istniejącej tabeli; nieznana nazwa daje ValueError z nazwą. |
| `src/manimcue/slides/present/__init__.py` | Usunięte --player i ścieżka Qt; pozostałe opcje przekazywane do ImGui. |
| `src/manimcue/slides/present/player.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `src/manimcue/slides/qt_utils.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `src/manimcue/slides/resources.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `src/manimcue/slides/wizard/__init__.py` | Pozostaje nieinteraktywne init; istniejący plik wymaga --force / --merge. |
| `src/manimcue/slides/wizard/wizard.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `tests/conftest.py` | Usunięte zmienne Qt; izolowane cwd dla workerów GL, jawny środowiskowy skip D48 bez decku, znaczniki slow dla przeniesionych prób. |
| `tests/slides/conftest.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/slides/test_checkhealth.py` | Usunięte wykrywanie wiązań Qt. |
| `tests/slides/test_main.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/slides/test_present.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/slides/test_qt_utils.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `tests/slides/test_wizard.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_clip_layers.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_frame_buffer.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_imgui_cli.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_imgui_composition.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_imgui_input.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_imgui_shared_imports.py` | Istniejący interpreter zamiast uv --with; brak Playwright daje środowiskowy skip, bez instalacji. |
| `tests/test_layers.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_live_ce.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_live_ce_player.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `tests/test_live_checkpoint.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_live_layers.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `tests/test_live_session.py` | Usunięty test odbiornika Qt; launcher konsolowy i python -m dostają src worktree na początku PYTHONPATH. |
| `tests/test_measure_clips.py` | Usunięty kod / testy Qt wskazane przez D50; testy rozliczone wyżej. |
| `tests/test_notes_overlay.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_persistent_live.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_player_keys.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_presenter_state.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_preview_alpha_border.py` | Zachowane modele/backend; usunięta zależność Qt i/lub dodany odpowiednik ImGui według tabeli. |
| `tests/test_imgui_migration.py` | Nowe integracje CE/GL, upload, checkpointy, D33, gesty, przepustowość i przebieg CLI. |
| `reports/REPORT-11a.md` | Ten raport i dowody weryfikacji. |

`uv.lock`: `uv lock --offline --cache-dir .tmp/uv-cache` zakończył się kodem 1:
`imgui-bundle==1.93.0` nie występuje w lokalnym cache. Sieci nie użyto. Lock pozostaje
niezmieniony i nadal zawiera Qt; zgodnie z poleceniem użytkownika aktualizuje go Claude. Druga próba
`uv lock --offline --no-build --cache-dir .tmp/uv-cache` po skopiowaniu wyłącznie metadanych
z istniejącego globalnego cache również zwróciła kod 1: `srt` nie ma używalnego wheela.
Nie kopiowano zainstalowanych pakietów ani nie budowano/instalowano zależności.

## Weryfikacja kryteriów 1–6

Wszystkie polecenia z worktree i interpreterem głównego repo:

```powershell
$env:PYTHONPATH='D:/Programming/Python/manim/manim-cue-11a/src'
$env:TMP="$PWD/.tmp"
$env:TEMP=$env:TMP
$PY='D:/Programming/Python/manim/manim-cue/.venv/Scripts/python.exe'
```

PowerShell usuwa pusty argument `-m ""` przy wywołaniu programu natywnego. Dlatego
`.tmp/run_tests.py` wywołuje `pytest.main([*sys.argv[1:], '-m', ''])` pod osłoną
`if __name__ == '__main__'` wymaganą przez spawn na Windows. `.tmp/capture_tests.py`
uruchamia ten plik tym samym interpreterem i zapisuje log UTF-8. Wybór znaczników jest pełny.
Nie stosowano xdist, wyłączenia GPU ani ukrywania niepowodzeń.

1. **Tabela i migracja zaległości — wykonane; odbiór pomiarów w pełnym zestawie poniżej.**
   Tabela obejmuje 213 funkcji testowych, w tym modele z plików mieszanych.
   `tests/test_imgui_migration.py` obejmuje 76 przypadków z prawdziwymi procesami i GL.
   Testy funkcyjne i obrazu przeniesiono; częściowe odpowiedniki starszych dodatkowych prób
   są jawnie oznaczone. Zestaw nie udaje pokrycia zdarzeń usuniętego adaptera Qt.
2. **Kod i pyproject zaliczone; wyjątek uv.lock do aktualizacji przez Claude.**
   Skan AST importów w `src/tests/examples/scripts`: **0 importów Qt**; pyproject: **0 zależności Qt**.
   Sześć wystąpień literałów `qtpy` / `PySide6` znajduje się wyłącznie w asercjach negatywnych.
   Dowód: `.tmp/qt-scan.json`. Lock pozostaje niezmieniony po dwóch nieudanych próbach offline,
   więc całe kryterium 2 nie jest jeszcze zaliczone. Nie uruchamiano resolvera z siecią.
3. **Test podprocesu zaliczony; świeży venv i próba Demo pozostają Claude.**
   `tests/test_imgui_cli.py::test_present_import_and_start_do_not_load_qt` sprawdza `sys.modules`
   mimo PySide6 zainstalowanego w środowisku. Uruchamia rzeczywisty backend ImGui i zatrzymuje
   dopiero wejście do pętli `immapp.run`, aby nie otwierać okna w tym teście negatywnym.
   Rzeczywiste App, dekodery i GL sprawdza osobny przebieg skip-all.
   Świeżego venv nie utworzono zgodnie z zakazem instalacji i zmian venv.
4. **CLI i init zaliczone w dotychczasowych przebiegach.**
   Pomoc bez wizard/--player; niepoprawne indeksy kończą się błędem z wartością indeksu po angielsku.
   `init`: nowy plik, istniejący bez flag (błąd, bajty bez zmian), --force i --merge.
   Testy: `tests/slides/test_main.py::test_help_without_wizard`, `tests/test_imgui_cli.py`,
   `tests/slides/test_wizard.py`, `tests/slides/test_present.py`.
5. **Klawisze zaliczone.**
   `tests/test_player_keys.py`: domyślne mapowania, wszystkie nazwy tabeli, nieznana nazwa
   w błędzie walidacji i nieznany kod. Testy nie importują prawdziwego Qt.
6. **Pełny przebieg jeszcze nie jest zielony.** Dwa testy PoC wymagają decyzji o rozszerzeniu
   listy plików, a pojedynczy wynik pomiarowy 716 ms wymagał sprawdzenia powtarzalności.
   Wszystkie siedem pominięć ma powód środowiskowy, opisany niżej.

### Polecenia i wyniki

| Polecenie po `$PY` | Wynik | Log |
|---|---|---|
| `.tmp/run_tests.py -q -ra --basetemp=.tmp/pytest-full-11a` | 858 passed, 47 failed, 6 errors, 7 skipped; 1487,62 s | `.tmp/full-11a.log` |
| `.tmp/capture_tests.py .tmp/focused-11a.log tests/test_imgui_migration.py tests/test_imgui_composition.py tests/test_imgui_live_checkpoint.py tests/test_imgui_prefetch.py tests/slides/test_present.py tests/test_live_session.py -x -q -ra --basetemp=.tmp/pytest-focused-11a` | **145 passed**; 356,83 s | `.tmp/focused-11a.log` |
| `.tmp/capture_tests.py .tmp/restore-final.log tests/test_imgui_migration.py -k thirty_restore -x -q -ra --basetemp=.tmp/pytest-restore-final` | **2 passed**, 74 deselected; 51,95 s | `.tmp/restore-final.log` |
| `.tmp/capture_tests.py .tmp/full-final-11a.log -q -ra --basetemp=.tmp/pytest-full-final-11a` | 915 passed, 3 failed, 7 skipped; 715,61 s | `.tmp/full-final-11a.log` |
| `.tmp/capture_tests.py .tmp/migration-boundary-final.log tests/test_imgui_migration.py -x -q -ra --basetemp=.tmp/pytest-migration-boundary-final` | **76 passed**; 257,03 s | `.tmp/migration-boundary-final.log` |
| `.tmp/capture_tests.py .tmp/full-third-11a.log -q -ra --basetemp=.tmp/pytest-full-third-11a` | w trakcie | `.tmp/full-third-11a.log` |

Pierwszy przebieg ujawnił niedostępny cache GL w workerach uruchamianych przez spawn:
proces dziecka nie dziedziczy singletonu konfiguracji pytesta. Fixture daje teraz tym testom
cwd z izolowanym `custom_config.yml`, wskazującym zapisywalny cache w worktree. Bez zmian Manima.
W teście launchera poprawiono też PYTHONPATH: katalog testowej komendy nie może zastępować
ścieżki `src` worktree i nieświadomie sprawdzać kodu głównego repo.

W początkowej wersji nowego harnessu 30 restore klip był wideo zamiast oryginalnego PNG.
Poprawiono materiał. Zachowano twardy próg **500–700 ms od żądania do granicy** oraz limit
**<50 ms** dla poll/read. Osobno raportowany jest czas od RESTORE_START. W pełnym drugim
przebiegu jedna próba GL miała 716,18 ms (próg nie został podniesiony); Cairo 622–651 ms.
Po wzmocnieniu warunku `settled` harness czeka również na przyjęcie granicznego obrazu cue
i ACK, zamiast polegać wyłącznie na statusie zakończenia. Powtórzony moduł: 76 passed,
GL maks. 662,41 ms, Cairo maks. 653,98 ms. Pierwotny przekroczony wynik pozostaje w raporcie;
nie przypisujemy mu niepotwierdzonej przyczyny sprzętowej.

Siedem pominięć:

- 4 warianty pomiaru D48: brak wyrenderowanego `MANIMCUE_D48_DECK`; próbę z odblokowanym ekranem
  wykonuje Claude. To istniejąca nieblokująca 0.1.0 próba 10d/8.
- 1 bramka Pyodide: brak zainstalowanego Playwright; test nie instaluje go przez uv --with.
- 1 korpus CE TeX: `latex failed but did not produce a log file`.
- 1 korpus GL TeX: `LaTeX compilation failed`.

Ruff na wszystkich zmienionych plikach Python: check zaliczony; końcowe check i format --check
po ostatnim pełnym przebiegu. Kontrola plików przekazywanych w diffie: UTF-8 bez BOM i LF zaliczone.
`git diff --check` bez błędów. Setup.ps1/setup.sh nie uruchamiano, bo instalują pakiety i synchronizują venv.

## Czas

Start około 00:58, Europe/Warsaw. Stan około 02:16: **~1,3 h z budżetu 12 h**,
stop 24 h nieosiągnięty. Czas testów i oczekiwania na ich wynik wliczony.
Końcowy stan po ostatnim przebiegu zostanie dopisany poniżej.

## Dodatkowa zależność poza listą plików kontraktu

`experiments/f5i_imgui/desktop.py::media` importuje `make_video` z usuwanego
`examples/measure_clips.py`. Stąd dwa rzeczywiste niepowodzenia PoC:
`test_desktop_smoke_one_clip_with_info` i `test_web_smoke_same_stage_in_browser`
z `ModuleNotFoundError: No module named 'measure_clips'`.
Kontrakt wymienia usuwane przykłady i katalog `scripts/`, ale nie ten eksperyment.
Przygotowano do decyzji użytkownika `.tmp/11a-poc-helper.patch`: przeniesienie samego
pomocnika CE (bez Qt, bez zmiany metody pomiaru) do PoC. Plik eksperymentu pozostaje
niezmieniony do wyjaśnienia zakresu. Nie maskujemy tych dwóch niepowodzeń jako środowiskowych.

## Domknięcie przez Claude (2026-11-06)

Codex zatrzymał limit użycia w trakcie trzeciego pełnego przebiegu; resztę wykonał Claude.

- **PoC f5i:** pomocnik `make_video` przeniesiony do `experiments/f5i_imgui/desktop.py`
  (łatka `.tmp/11a-poc-helper.patch` bez zmian metody, `FPS` = 60 jak w źródle).
- **Styl forka:** codex przeformatował wprost wskazane pliki `src/manimcue/slides` i `tests/slides`,
  wyłączone z ruff (D13). Formatowanie cofnięte do stylu upstreamu (88 kolumn, ręczne układy
  forka z HEAD); zostały tylko zmiany znaczeniowe.
- **Rebase** na `develop` (84c9374): konflikt w README rozwiązany — sekcja autorstwa zostaje,
  zdanie o prefetchu bez Qt („The web player does not prefetch”).
- **`uv.lock`:** `uv lock` z siecią — usunięte pyside6 (×5 pakietów), shiboken6, qtpy, pytest-qt;
  zero wystąpień Qt w locku (kryterium 2 zaliczone).
- **Świeży venv** (`uv sync` w worktree, osobny od głównego): `find_spec` PySide6 i qtpy → None;
  `manim-cue --help` bez `wizard`, `present --help` bez `--player` (kryteria 3–4).
- **Pełny przebieg** w tym venv: `pytest -m "" -q -ra` → **919 passed, 6 skipped** w 717,66 s.
  Pominięcia środowiskowe: 4× pomiar D48 (10d/8, nieblokujący), Pyodide bez Playwright,
  korpus TeX manimgl (`LaTeX compilation failed`). Kryterium 6 zaliczone.
- **Okno:** `manim-cue present Demo --skip-all --exit-after-last-slide` (venv bez Qt, deck
  z głównego repo) otworzył player ImGui, przeszedł wszystkie slajdy z procesami live i wyszedł
  z kodem 0 (kryterium 3).

Wszystkie kryteria 1–6 zaliczone. Czas łącznie ~2 h z budżetu 12 h.
