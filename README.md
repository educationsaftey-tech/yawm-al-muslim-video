# فيديو أنيميشن «يوم المسلم»

فيديو موشن جرافيك عمودي عن **«يوم المسلم»** من مطلع الفجر حتى هدوء الليل، مصمم ومصدّر بالكود بدقة **Full HD (`1080×1920`، `30fps`، `42` ثانية)** مع صوت طبيعي هادئ.

## تحميل الفيديو مباشرة
انتقل إلى صفحة **Releases** ثم اضغط على **`yawm_al_muslim.mp4`** تحت قسم **Assets** لتحميل الفيديو مباشرة على الموبايل أو الكمبيوتر.

## ملفات المشروع
- `yawm_al_muslim.mp4` — متاح في قسم **Releases** (`17.41 MB`، ترميز `H.264 + AAC`).
- `scene.html` — محرك الأنيميشن التفاعلي (HTML/SVG/Canvas).
- `make_audio.py` — مولّد الخلفية الصوتية الطبيعية الهادئة.
- `render_video.py` — سكربت تصدير الفيديو عبر Playwright و`ffmpeg`.

## إعادة توليد الفيديو محلياً
```bash
python3 make_audio.py
python3 render_video.py --preview   # معاينة لقطات المشاهد
python3 render_video.py --render    # تصدير ملف yawm_al_muslim.mp4
```
