# Indominus Rex (Minecraft 1.20.1 · Forge 47.x · GeckoLib 4)

Adds **one mob** and **one spawn egg**:

* **Indominus Rex** – a ~16-block-long white/grey predator (300 HP, 20 damage bite, fast sprint).
  Roars when it spots a target, runs when hunting, bites with a wind-up animation, stomps with
  your own footstep sounds, head follows what it looks at. Hunts players, villagers and animals.
* **Indominus Rex Spawn Egg** – in the *Spawn Eggs* creative tab. (No natural spawning.)

All sounds (roars, footsteps, running) come from the audio files you provided, cut and converted
to mono OGG. The model, texture and animations are generated procedurally (see `src/main/resources/assets/indominusrex`).

## Install
1. Minecraft **1.20.1** + Forge **47.2.0+**
2. **GeckoLib 4.4.x (1.20.1 Forge)** into `mods/`
3. `build/libs/indominusrex-1.0.0.jar` into `mods/`

## Build the jar
**GitHub (phone friendly):** create a repo, upload this folder's contents, open *Actions → Build mod jar → Run workflow*,
then download the `indominusrex-jar` artifact. (`.github/workflows/build.yml` does everything.)

**Termux:** `bash build_termux.sh` (installs JDK 17 + Gradle 8.1.1, then builds; needs ~2 GB RAM and some patience).

**PC:** JDK 17 + Gradle 8.1.1 → `gradle build` (or open in IntelliJ and import as Gradle project).
Result: `build/libs/indominusrex-1.0.0.jar`.

> Note: this project was written without access to Maven/Forge servers, so it has **not been compiled against the real
> Forge/GeckoLib jars yet**. If the build prints an error, send the first error lines and it is a quick fix.

## Tweak
Everything is in `entity/IndominusRexEntity.java` (top constants: health, speed, damage, roar/bite timings).
Hitbox: `registry/ModEntities.java` (`sized(3.0F, 4.8F)`). Texture: `textures/entity/indominus_rex.png` (512x256).

## Türkçe özet
* Mod: sadece Indominus Rex + tek spawn egg (Yaratıcı mod → *Spawn Eggs* sekmesi).
* Kurulum: Forge 47.2.0+ ve **GeckoLib 4.4+** `mods` klasörüne, sonra `indominusrex-1.0.0.jar`.
* Derleme: GitHub Actions (telefondan) ya da Termux'ta `bash build_termux.sh`.
