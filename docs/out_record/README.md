# docs/out_record

The small files of the run folder `out/`, copied here on 2026-12-17 before that folder was deleted from the working machine. `out/` is ignored by git and held 2.8 GB.

Kept here, with the same sub-paths as under `out/`: the result summaries (`.json`, `.txt`), the run logs, the scripts and patches that sat next to the runs, and the demo videos with their voice track and subtitles.

Not kept, because of their size: the generated datasets and per-question rows (`.jsonl`, 1.7 GB), the embedding arrays (`.npz`, 1.2 GB), the rendered frames of `v2_frames/` (`.png`, 99 MB) and four `.tgz` bundles. They are gone, and getting them back means running the pipeline again.

The reports and figure builders under `docs/` and `paper/` name paths under `out/`. A path that points at a summary file can be read from here by replacing `out/` with `docs/out_record/`.
