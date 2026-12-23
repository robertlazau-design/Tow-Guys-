from PIL import Image; import glob,os
O='/home/claude/tow-guys-/public/film/letters/'; os.makedirs(O,exist_ok=True); t=0
for f in glob.glob('gl/*.png'):
    n=os.path.basename(f)[:-4]; im=Image.open(f).convert('RGBA'); im.save(O+n+'.webp',quality=80,alpha_quality=85,method=6); t+=os.path.getsize(O+n+'.webp')
print(len(glob.glob('gl/*.png')),im.size,t//1024,'KB total')
