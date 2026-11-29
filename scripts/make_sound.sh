#!/bin/sh
set -e
mkdir -p video/audio
ffmpeg -v error -y \
 -f lavfi -i "anoisesrc=color=brown:seed=7:duration=45:sample_rate=48000:amplitude=0.9" \
 -f lavfi -i "anoisesrc=color=brown:seed=19:duration=45:sample_rate=48000:amplitude=0.9" \
 -f lavfi -i "anoisesrc=color=pink:seed=3:duration=45:sample_rate=48000:amplitude=0.8" \
 -filter_complex "\
[0:a]lowpass=f=420,volume='0.55+0.4*sin(2*PI*t/7.3)':eval=frame[sl];\
[1:a]lowpass=f=420,volume='0.55+0.4*sin(2*PI*t/7.3+0.9)':eval=frame[sr];\
[sl][sr]join=inputs=2:channel_layout=stereo[sea];\
[2:a]bandpass=f=1100:width_type=h:w=1200,highpass=f=350,volume='(if(lt(t,25.5),0.08,if(lt(t,28),0.08+1.22*(t-25.5)/2.5,if(lt(t,32),1.3,if(lt(t,34.5),1.3-1.2*(t-32)/2.5,0.10)))))*(0.72+0.28*sin(2*PI*t/2.3)*sin(2*PI*t/5.1))':eval=frame,aformat=channel_layouts=stereo,adelay=0|23[wind];\
[sea][wind]amix=inputs=2:weights='0.5 1':normalize=0,afade=t=in:st=0:d=2,afade=t=out:st=42.5:d=2.5,loudnorm=I=-26:TP=-3:LRA=14[out]" \
 -map "[out]" -ar 48000 -c:a pcm_s16le video/audio/bed.wav
