# فيديو أنيميشن «يوم المسلم»

فيديو موشن جرافيك عمودي عن **«يوم المسلم»** من مطلع الفجر حتى هدوء الليل، مصمم ومصدّر بالكود بدقة **Full HD (`1080×1920`، `30fps`، `42` ثانية)** مع صوت طبيعي هادئ.

## تحميل الفيديو مباشرة
- **[اضغط هنا لتحميل فيديو يوم المسلم (`yawm_al_muslim.mp4` — 17.4 MB)](https://github.com/educationsaftey-tech/yawm-al-muslim-video/raw/main/yawm_al_muslim.mp4)**
- أو افتح صفحة الملف: [`yawm_al_muslim.mp4`](https://github.com/educationsaftey-tech/yawm-al-muslim-video/blob/main/yawm_al_muslim.mp4) ثم اضغط زر **Download**.

## ملفات المشروع
- `yawm_al_muslim.mp4` — الفيديو النهائي (`1080×1920`، `42` ثانية، `30fps`، ترميز `H.264 + AAC`).
- `scene.html` — محرك الأنيميشن التفاعلي (HTML/SVG/Canvas).
- `make_audio.py` — مولّد الخلفية الصوتية الطبيعية الهادئة.
- `render_video.py` — سكربت تصدير الفيديو عبر Playwright و`ffmpeg`.

## إعادة توليد الفيديو محلياً
```bash
python3 make_audio.py
python3 render_video.py --preview   # معاينة لقطات المشاهد
python3 render_video.py --render    # تصدير ملف yawm_al_muslim.mp4
```
