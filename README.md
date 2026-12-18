<img width="1033" height="781" alt="لقطة شاشة 2026-12-18 211754" src="https://github.com/user-attachments/assets/7d43822a-4357-437a-bc58-bda57348f94a" />

# OW2 Route & Roster Utility

سويت هذي الأداة البسيطة لنظام **Windows** عشان تجمع أهم الأشياء اللي أحتاجها وأنا ألعب **Overwatch 2** في مكان واحد وبدون تشتيت. فيها **3 لغات** (عربي، إنجليزي، وإسباني) وتقدر تغير لون الثيم من الإعدادات على راحتك.

### وش تقدر تسوي فيها؟
- **اختيار أبطال عشوائي:** مع قائمة استبعاد (Blacklist)، بروفايلات تحفظها، وتحديات خفيفة لو تبي تغيّر جو.
- **سجل مباريات + وضع مصغّر:** تحفظ آخر 20 مباراة وتتابع الفوز والخسارة والتعادل باختصارات سريعة (`F9` فوز | `F10` خسارة | `F11` نافذة مصغّرة مثبتة فوق الشاشة).
- **مساعد الكاونتر والتشكيلة:** يقترح لك كاونترات ضد الخصم، ويحلل تناسق فريقك (الهيل، الحركة، التغطية الجوية، والـ CC).
- **خرائط وخطط:** 33 خريطة مع شرح خطط (Dive / Brawl / Poke / Boop) لطورَي 5v5 و 6v6.
- **إحصائيات الأبطال:** نسب الفوز والخسارة والاختيار مباشرة من [OverFast API](https://overfast-api.tekrop.fr/).
- **فحص تأخر AWS:** يعطيك قراءة تقريبية لزمن الاتصال بمناطق AWS (البحرين، أوروبا، أمريكا، آسيا).

> **تنويه سريع:** الأداة غير تابعة لـ Blizzard أبداً. **ميزة حظر السيرفرات مقفلة حالياً ومُعطّلة مؤقتاً** لين ما تتوفر عناوين IP مؤكدة لسيرفرات Overwatch الفعلية (موجود بس زر لإزالة أي قواعد جدار ناري قديمة). استعنت بشوية AI في ترتيب الكود.

---

# English

I built this lightweight **Windows** companion app to keep the tools I actually use while playing **Overwatch 2** in one clean place. It supports **3 languages** (Arabic with RTL, English, and Spanish) and lets you pick your own accent color from the settings.

### What's inside?
- **Hero Randomizer:** Role-based random picks with a blacklist, saved profiles, and optional challenges.
- **Match History & Mini Overlay:** Tracks your last 20 matches with a Win/Loss/Draw counter and quick hotkeys (`F9` Win | `F10` Loss | `F11` pinned mini-overlay).
- **Counter & Synergy Helper:** Suggests counters against enemy heroes and checks 5v5 team synergy (healing, mobility, hitscan, and CC).
- **Maps & Comp Guides:** 33 maps covered with Dive / Brawl / Poke / Boop guides for both 5v5 and 6v6.
- **Global Hero Stats:** Win, loss, and pick rates pulled from [OverFast API](https://overfast-api.tekrop.fr/).
- **AWS Latency Check:** Measures approximate TCP latency to AWS regions (Bahrain, Europe, North America, Asia).

> **Heads-up:** Not affiliated with or endorsed by Blizzard Entertainment. **Server blocking is currently locked/disabled** until verified Overwatch server IP ranges are available (only a button to clear old firewall rules is active). Built with a little help from AI for organizing parts of the code.

---

### التشغيل السريع / Quick Start
```bash
pip install -r requirements.txt
python ow_helper.py
<img width="1033" height="781" alt="image" src="https://github.com/user-attachments/assets/1db6d187-b43f-4db4-9e95-0113969d3ab7" />
