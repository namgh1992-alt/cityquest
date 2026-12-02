#!/bin/sh
# 테스트용: 저장소 빌드 결과를 복사하고 three.js 경로만 로컬로 바꿔요(CDN 차단 환경)
W=/home/claude/test/www; G=/home/claude/game
for f in city_glb.js icons.webp skin_start.webp skin_login.webp; do ln -sf $G/$f $W/$f; done
for f in $G/*_glb.js; do ln -sf $f $W/; done
ln -sfn /home/claude/vendor/three $W/three
sed 's#https://cdn.jsdelivr.net/npm/three@0.186.0/#/three/#' $G/game.html > $W/game.html
