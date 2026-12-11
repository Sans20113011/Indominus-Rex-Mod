Optional: Python scripts that generated the model (geo.json), texture (png), animations and sound clips.
They are NOT needed to build the mod. Paths inside build_all.py / make_sounds.py point to the original work folder - edit them if you re-run.
  rex_build.py     -> bones + cubes (edit proportions here)
  rex_texture.py   -> procedural scale texture
  rex_anim.py      -> walk/run (IK), idle, bite, roar
  make_sounds.py   -> cuts + converts the uploaded mp3 files to mono OGG (needs ffmpeg)
