# caminhos do Escultor 3D: source tools/esc_env.sh (na raiz do projeto)
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; NODE="$(ls "$RAIZ"/.tools/dl_node/x/node-*/node.exe | tail -1)"
export FFMPEG="$(cygpath -m "$(ls "$RAIZ"/.tools/dl_ffmpeg/x/ffmpeg-*/bin/ffmpeg.exe | tail -1)")"; KIT="$RAIZ/.tools/escultor-3d-novo/plugins/escultor-3d/kit"
export PATH="$(cygpath -u "$(dirname "$FFMPEG")"):$(cygpath -u "$(dirname "$NODE")"):$PATH" KIT
