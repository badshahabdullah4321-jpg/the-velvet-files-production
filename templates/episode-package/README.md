# Episode package template

This directory is a blank production template, not an approved episode.

## Create a working package

From the repository root:

```bash
python tools/create_episode_package.py S01E01 "Working title"
```

This creates `episodes/S01E01/` without overwriting an existing folder. Replace the placeholder synopsis and script, fill the CSV breakdowns, and add licensed assets.

## Validate a package

```bash
python tools/validate_episode_package.py episodes/S01E01
```

The validator checks required files, metadata basics, unique IDs, scene references, asset references, file presence and SRT timestamp order/overlap. A PASS is structural only; it is not creative approval, rights clearance, or final media QC.

## Important
- Keep the package status at DRAFT until reviewed.
- Never mark an asset rights_status VERIFIED without retaining actual license/permission evidence.
- Keep the release approval file as NOT APPROVED until the owner explicitly approves the finished season.
- Do not use this blank template to overwrite existing canonical scripts or continuity records.
