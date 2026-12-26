set -eu
mkdir -p real
if test ! -f real.mp4; then
 curl -fLs 'https://www.pexels.com/download/video/15526409/' -o real.mp4
fi
ffmpeg -y -loglevel error -i real.mp4 -vf 'fps=60,scale=1080:1920:flags=lanczos' -q:v 2 -start_number 0 real/%03d.jpg
