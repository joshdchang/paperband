#!/bin/sh
# frames and sound into one film, a lighter one for the page and a smaller one for a phone.   ./finish.sh
cd "$(dirname "$0")"; V="-c:v libx264 -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart"; F="scale=in_range=pc:out_range=tv:out_color_matrix=bt709"
ffmpeg -v error -y -framerate 24 -i out/film/%05d.jpg -i out/sound.wav -vf "$F,format=yuv420p" $V -crf 16 -threads 6 -c:a aac -b:a 320k -shortest out/good-dog.mp4 && ffmpeg -v error -y -i out/good-dog.mp4 -vf scale=1280:-2:flags=lanczos $V -crf 22 -threads 6 -c:a aac -b:a 192k out/good-dog-phone.mp4
ffmpeg -v error -y -i out/good-dog.mp4 $V -crf 21 -maxrate 14M -bufsize 28M -threads 6 -c:a copy out/good-dog-web.mp4  # for the page
for f in out/good-dog.mp4 out/good-dog-web.mp4 out/good-dog-phone.mp4; do ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $f; ls -la $f; done
