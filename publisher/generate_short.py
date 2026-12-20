import asyncio, os, subprocess
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
W, H = 1080, 1920
VOICE = os.getenv("TTS_VOICE", "en-US-GuyNeural")
STORIES = [
("The Smart Fridge", ["I bought a smart fridge to make my life easier.","It started judging everything I put inside.","At midnight, I opened it for a snack.","The fridge said, You again? Seriously?","I said, I pay the bills around here.","It replied, Then pay for a gym membership.","I closed the door and felt personally attacked.","Five minutes later, it sent me a salad recipe.","I unplugged it to protect my feelings.","Now my dumb fridge and I are happy."]),
("The Lazy Alarm", ["My alarm clock promised to change my life.","At six, it rang like a fire truck.","I hit snooze and it went completely silent.","Then it spoke, Get up, champion.","I said, Champions need five more minutes.","It replied, You said that yesterday too.","I pulled the blanket over my head.","The alarm announced, Fine, enjoy being average.","I got up just to turn it off.","That clock is now sleeping in the garage."]),
("The Office Plant", ["Our office plant became the most popular employee.","Everyone said it was calm and productive.","It never complained or asked for a raise.","My boss even gave it a better desk.","I watered it and asked for career advice.","It dropped one leaf right onto my report.","I took that as a very clear review.","The boss said the plant showed great leadership.","I asked for a promotion too.","He told me to try photosynthesis first."]),
("The Talking Dog", ["My dog learned one human word: walk.","He used it every time I sat down.","I said, We just went outside.","He stared like I broke a contract.","Then he brought me his leash and shoes.","I asked who was taking who for a walk.","He barked and pointed at the door.","Apparently I am his full-time assistant.","He gets treats and I get exercise.","Honestly, he is a terrible boss."]),
("The Fitness App", ["I downloaded a fitness app to get healthier.","It asked for my daily activity goal.","I typed, Walk to the refrigerator.","The app suggested a more ambitious target.","I walked to the kitchen twice.","It congratulated me for a personal record.","Then it asked if I wanted a challenge.","I said no, I want a sandwich.","It tracked the sandwich as a meal.","Finally, an app that understands me."]),
("The Genius Student", ["My little brother said he was a genius.","He told me he finished all his homework.","I checked and every answer was blank.","He said, I am saving ink.","I asked how the teacher would grade it.","He said, They can use their imagination.","Then he asked me to sign the paper.","I told him that was not happening.","He said, Fine, I will sign yours too.","That kid is going places, probably detention."])
]

def getfont(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()

def wrap(draw, text, fnt, width):
    out, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textbbox((0,0), trial, font=fnt)[2] <= width: line = trial
        else:
            if line: out.append(line)
            line = word
    if line: out.append(line)
    return out

def make_card(title, caption, idx, path):
    colors = [(20,32,58),(35,25,55),(18,48,52),(52,32,25),(30,40,65)]
    im = Image.new("RGB",(W,H),colors[idx%len(colors)])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((70,90,1010,1830),radius=55,outline=(100,190,210),width=5)
    d.text((540,170),"CRAZY COMEDY HUB",font=getfont(48,True),fill=(255,220,100),anchor="mm")
    d.text((540,330),title.upper(),font=getfont(62,True),fill="white",anchor="mm")
    cx,cy=540,790
    d.ellipse((cx-105,cy-250,cx+105,cy-40),outline=(255,225,175),width=22)
    d.arc((cx-48,cy-175,cx+48,cy-85),10,170,fill=(255,225,175),width=10)
    d.ellipse((cx-55,cy-180,cx-30,cy-155),fill="white")
    d.ellipse((cx+30,cy-180,cx+55,cy-155),fill="white")
    d.line((cx,cy-40,cx,cy+300),fill=(100,220,255),width=28)
    side=-1 if idx%2 else 1
    d.line((cx,cy+40,cx-190*side,cy+180),fill=(100,220,255),width=24)
    d.line((cx,cy+40,cx+190*side,cy+160),fill=(100,220,255),width=24)
    d.line((cx,cy+300,cx-130,cy+500),fill=(255,220,100),width=26)
    d.line((cx,cy+300,cx+130,cy+500),fill=(255,220,100),width=26)
    d.rounded_rectangle((115,1370,965,1695),radius=42,fill=(250,250,245))
    f=getfont(47,True); lines=wrap(d,caption,f,740); y=1435+max(0,(4-len(lines))*25)
    for line in lines[:4]:
        d.text((540,y),line,font=f,fill=(22,30,45),anchor="mm"); y+=68
    d.text((540,1765),"FOLLOW FOR MORE FUNNY SHORTS",font=getfont(34,True),fill=(255,220,100),anchor="mm")
    im.save(path,quality=92)

async def main():
    now=datetime.now(timezone.utc); slot=(now.hour//3)%6
    title,lines=STORIES[(now.date().toordinal()+slot)%len(STORIES)]
    work=OUT/f"work_{now.strftime('%Y%m%d_%H%M%S')}"; work.mkdir(parents=True,exist_ok=True)
    clips=[]
    for i,line in enumerate(lines):
        img=work/f"scene_{i:02d}.jpg"; audio=work/f"scene_{i:02d}.mp3"; clip=work/f"clip_{i:02d}.mp4"
        make_card(title,line,i,img)
        await edge_tts.Communicate(line,VOICE,rate="+5%").save(str(audio))
        cmd=["ffmpeg","-y","-loop","1","-framerate","30","-i",str(img),"-i",str(audio),"-vf","scale=1080:1920,format=yuv420p","-af","apad=pad_dur=6","-t","6","-r","30","-c:v","libx264","-preset","ultrafast","-tune","stillimage","-c:a","aac","-b:a","128k","-shortest",str(clip)]
        subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); clips.append(clip)
    listing=work/"concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
    video=OUT/f"crazy_comedy_{now.strftime('%Y%m%d_%H%M%S')}.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(video)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    (OUT/"metadata.txt").write_text(f"TITLE={title} 😂 | Crazy Comedy Hub\nDESCRIPTION=An original comedy short from Crazy Comedy Hub. Subscribe for more funny stories! #shorts #comedy #funny\n",encoding="utf-8")
    print(f"VIDEO_CREATED={video}")

if __name__=="__main__": asyncio.run(main())
