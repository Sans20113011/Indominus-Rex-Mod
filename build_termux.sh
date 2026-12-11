#!/data/data/com.termux/files/usr/bin/bash
# Termux (Android) icin derleme betigi: Java 17 + Gradle 8.1.1 kurar ve modu derler.
# Kullanim:  bash build_termux.sh      -> cikti: build/libs/indominusrex-1.0.0.jar
set -e
GRADLE_VERSION=8.1.1

pkg update -y
pkg install -y openjdk-17 wget unzip

export JAVA_HOME="$PREFIX/lib/jvm/java-17-openjdk"
export PATH="$JAVA_HOME/bin:$PATH"

if [ ! -d "$HOME/gradle-$GRADLE_VERSION" ]; then
  wget -O "$HOME/gradle.zip" "https://services.gradle.org/distributions/gradle-$GRADLE_VERSION-bin.zip"
  unzip -q "$HOME/gradle.zip" -d "$HOME"
  rm -f "$HOME/gradle.zip"
fi

"$HOME/gradle-$GRADLE_VERSION/bin/gradle" build --no-daemon -Dorg.gradle.native=false
echo
echo "Hazir: $(ls build/libs/*.jar)"
