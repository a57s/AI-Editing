set -eu
for k in nor_gl diff rough; do curl -fsSL "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_${k}_2k.jpg" -o ${k}.jpg & done
curl -fsSL "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/studio_small_09_2k.hdr" -o studio.hdr &
wait
