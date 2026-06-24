from PIL import Image, ImageDraw, ImageFont
import os

os.makedirs('accidents', exist_ok=True)
img = Image.new('RGB', (640, 360), color=(73, 109, 137))
draw = ImageDraw.Draw(img)
draw.text((20, 160), "TEST SNAPSHOT", fill=(255,255,255))
img.save('accidents/test.jpg')
print('Created accidents/test.jpg')