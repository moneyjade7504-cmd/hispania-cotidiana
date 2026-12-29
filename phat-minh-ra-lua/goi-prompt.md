# Phát minh ra lửa (The Fire Inventor) — Gói prompt

Phong cách A3 Hang động tiền sử · 16:9 · 30 giây · lời dẫn tiếng Việt (thu riêng)
Trạng thái: đề xuất đã duyệt; prompt chưa được thử trên model nào.

---

## 1. Khối thống nhất chung

| Mục | Nội dung |
|---|---|
| Tỉ lệ / độ dài | 16:9 · phim hoàn chỉnh 30,0 giây |
| Nguồn quay | 4 đoạn tạo, mỗi đoạn 8 giây (mục tiêu, chưa kiểm tra trên model thật), cắt còn 7,5 + 7,5 + 8 + 7 = 30 giây |
| Nét vẽ | Vẽ tay 2D thô, viền đen không đều, đầu tròn tô trắng, tay chân que đen, mặt hoạt hình biểu cảm, đồ da thú, nền giấy nhẹ |
| Màu | Nâu đất, vàng đất; đêm xanh xám lạnh; lửa cam ấm lớn dần đến khi chiếm khung |
| Nhân vật | Ục, Tù trưởng Bô, Bé Tí — mô tả đầy đủ được lặp lại trong từng prompt |
| Âm thanh | Video sinh ra: KHÔNG lời nói, KHÔNG nhạc, chỉ giữ tiếng động. Lời dẫn và nhạc làm riêng, đặt trên dòng thời gian phim |
| Chữ | Không có chữ trong video sinh ra. Phụ đề tiếng Việt thêm lúc dựng |

---

## 2. Prompt từng đoạn (dùng độc lập, dán nguyên văn)

### Đoạn 1 — "Hai que củi" (giữ 0–7,5s → phim 0–7,5s)

```text
OUTPUT: One 8-second 2D animated clip, 16:9 landscape. Source 1 of 4. The first 7.5 seconds will be used.

DRAWING STYLE: Crude hand-drawn 2D cartoon animation on a subtle paper texture. Irregular thick black outlines, characters with white-filled round heads, thin black stick limbs, simple expressive cartoon eyes, eyebrows and mouths, and animal-hide clothing. Earthy ochre and brown prehistoric scenery with small warm fire accents. Flat 2D drawing, no 3D shading. Identical character design, constant line weight and strict temporal consistency throughout.

CHARACTERS (exactly three people in this clip, no one else):
- UG, a young adult man: tall and skinny stick body, white-filled round head, three spiky black hair tufts on top of his head, one thick continuous black unibrow, a small gap in his front teeth, a short spotted leopard-hide tunic worn over one shoulder.
- CHIEF BO, an elderly man: short and heavy with a big round belly, white-filled round bald head wearing a headband made of small bones, a bushy gray beard, a long dark-brown bear-hide cloak.
- TI, a small child about half the height of an adult: white-filled round head with one short black topknot ponytail on top, small round eyes, a short tan animal-hide dress.

LOCATION AND LAYOUT: The mouth of a rocky cave at night, seen from the side. Left half of the frame: the cave interior with a pile of fur sleeping hides on the floor and a hanging animal-hide curtain at the cave entrance. Center: a small stone-ringed fire pit on the ground just right of the curtain. Right half: a snowy rocky plain under a cold blue-gray night sky with falling snow. Keep the cave on the left and the snow on the right.

PALETTE: earthy ochre and brown rock, cold blue-gray night and snow, and a tiny warm orange accent only where the first spark appears.

OPENING STATE: The fire pit is cold and dark. UG kneels at the fire pit, spinning one wooden fire stick between his palms against a second flat wooden stick on the ground. CHIEF BO stands left of the pit near the curtain, holding a knobby wooden club. TI stands right of UG with a fur blanket wrapped around her shoulders.

TIMED ACTION:
[0.0-3.5s] Wide shot. Snow blows across the frame. All three shiver, teeth chattering. UG spins the stick frantically, sweat drops flying from his head. CHIEF BO rolls his eyes, unimpressed. TI clutches her fur blanket tighter.
[3.5-6.0s] The camera pushes in to UG's hands. A thin wisp of smoke curls up, then a tiny orange spark pops into a small flame in the dry grass of the pit.
[6.0-8.0s] Medium close-up of UG. His eyes go wide and his mouth drops open in astonishment; he stares at the tiny flame, still holding both sticks.

ENDING STATE: a tiny flame in the dry grass of the fire pit; UG kneeling beside it holding both fire sticks, amazed.

SOUND: No speech, no narration, no music. Only natural sound effects: howling wind, chattering teeth, the squeak of wood rubbing on wood, and a soft pop when the spark appears at about 5 seconds.

NEGATIVES: no photorealism, no 3D rendering, no extra characters, no duplicate characters, no duplicate props, no extra limbs, no changes to hair, faces or clothing, no visible words, letters, numbers, subtitles, captions, speech bubbles, logos or watermarks, no generated speech, no background music.
```

### Đoạn 2 — "Người hùng" (giữ 0–7,5s → phim 7,5–15s)

```text
OUTPUT: One 8-second 2D animated clip, 16:9 landscape. Source 2 of 4. The first 7.5 seconds will be used.

DRAWING STYLE: Crude hand-drawn 2D cartoon animation on a subtle paper texture. Irregular thick black outlines, characters with white-filled round heads, thin black stick limbs, simple expressive cartoon eyes, eyebrows and mouths, and animal-hide clothing. Earthy ochre and brown prehistoric scenery with small warm fire accents. Flat 2D drawing, no 3D shading. Identical character design, constant line weight and strict temporal consistency throughout.

CHARACTERS (exactly three people in this clip, no one else):
- UG, a young adult man: tall and skinny stick body, white-filled round head, three spiky black hair tufts on top of his head, one thick continuous black unibrow, a small gap in his front teeth, a short spotted leopard-hide tunic worn over one shoulder.
- CHIEF BO, an elderly man: short and heavy with a big round belly, white-filled round bald head wearing a headband made of small bones, a bushy gray beard, a long dark-brown bear-hide cloak.
- TI, a small child about half the height of an adult: white-filled round head with one short black topknot ponytail on top, small round eyes, a short tan animal-hide dress.

LOCATION AND LAYOUT: The mouth of a rocky cave at night, seen from the side. Left half of the frame: the cave interior with a pile of fur sleeping hides on the floor and a hanging animal-hide curtain at the cave entrance. Center: a small stone-ringed fire pit on the ground just right of the curtain. Right half: a snowy rocky plain under a cold blue-gray night sky with falling snow. Keep the cave on the left and the snow on the right.

PALETTE: earthy ochre and brown rock, cold blue-gray night and snow, and a warm orange campfire glow that lights the characters' faces.

OPENING STATE: Medium shot. A tiny flame in the dry grass of the fire pit. UG kneels beside it holding two wooden fire sticks, amazed. CHIEF BO stands left of the pit holding a knobby wooden club. TI stands right of the pit with a fur blanket around her shoulders.

TIMED ACTION:
[0.0-2.0s] The flame catches the kindling and grows into a warm, cheerful campfire. The camera pulls back to a wide shot showing all three.
[2.0-5.0s] CHIEF BO tucks his club under one arm and lifts UG high over his head in triumph. UG lets go of the two fire sticks; they fall onto the ground right beside the fire pit and stay there. TI hops and dances in a circle, her fur blanket flapping on her shoulders.
[5.0-8.0s] CHIEF BO sets UG down. All three crouch around the campfire and stretch their hands toward the warmth, with big happy smiles.

ENDING STATE: wide shot of all three warming their hands around the campfire. CHIEF BO holds his club, TI has her fur blanket on her shoulders, and the two fire sticks lie on the ground beside the fire pit.

SOUND: No speech, no narration, no music. Only natural sound effects: the fire catching with a soft whoosh, crackling flames, happy wordless cheering and claps, and footsteps on rock.

NEGATIVES: no photorealism, no 3D rendering, no extra characters, no duplicate characters, no duplicate props, no extra limbs, no changes to hair, faces or clothing, no visible words, letters, numbers, subtitles, captions, speech bubbles, logos or watermarks, no generated speech, no background music.
```

### Đoạn 3 (bản sửa v2, 10 giây) — dùng bản này
Lý do sửa: Đoạn 2 đã duyệt giữ từ 2,5s đến 8s (mất 2,5s đầu bị lặp), nên Đoạn 3 kéo dài 10s và mở đúng khung cuối Đoạn 2 (cả ba ngồi sưởi, gậy nằm dưới đất). Giữ 0–10s → phim 13–23s.

```text
OUTPUT: One 10-second 2D animated clip, 16:9 landscape. Source 3 of 4. All 10 seconds will be used.

DRAWING STYLE: Crude hand-drawn 2D cartoon animation on a subtle paper texture. Irregular thick black outlines, characters with white-filled round heads, thin black stick limbs, simple expressive cartoon eyes, eyebrows and mouths, and animal-hide clothing. Earthy ochre and brown prehistoric scenery with small warm fire accents. Flat 2D drawing, no 3D shading. Identical character design, constant line weight and strict temporal consistency throughout.

CHARACTERS (exactly three people in this clip, no one else):
- UG, a young adult man: tall and skinny stick body, white-filled round head, three spiky black hair tufts on top of his head, one thick continuous black unibrow, a small gap in his front teeth, a short spotted leopard-hide tunic worn over one shoulder.
- CHIEF BO, an elderly man: short and heavy with a big round belly, white-filled round bald head wearing a headband made of small bones, a bushy gray beard, a long dark-brown bear-hide cloak.
- TI, a small child about half the height of an adult: white-filled round head with one short black topknot ponytail on top, small round eyes, a short tan animal-hide dress.

LOCATION AND LAYOUT: The mouth of a rocky cave at night, seen from the side. Left half of the frame: the cave interior with a pile of fur sleeping hides on the floor and a hanging animal-hide curtain at the cave entrance. Center: a small stone-ringed fire pit on the ground just right of the curtain, with a cheerful campfire burning. Right half: a snowy rocky plain under a cold blue-gray night sky with falling snow. Keep the cave on the left and the snow on the right.

PALETTE: earthy ochre and brown rock, cold blue-gray night and snow, and warm orange fire that grows larger and brighter through the clip.

OPENING STATE: Wide shot. All three crouch around the cheerful campfire, stretching their hands toward the warmth with big happy smiles: CHIEF BO on the left, UG in the middle, TI on the right with her fur blanket on her shoulders. CHIEF BO's knobby wooden club lies on the ground at his feet. Two wooden fire sticks lie on the ground beside the fire pit.

TIMED ACTION:
[0.0-2.5s] All three rub their hands and sigh happily in the warmth, faces glowing orange.
[2.5-4.5s] TI tosses her fur blanket into the fire. The flames jump higher. All three grin.
[4.5-6.5s] CHIEF BO picks up his knobby club from the ground and tosses it into the fire. The flames shoot up tall and bright.
[6.5-8.5s] The tall flames lick the hanging hide curtain at the cave entrance and the curtain catches fire. The three keep smiling with their eyes closed, not noticing.
[8.5-10.0s] The fire spreads from the curtain onto the fur sleeping hides inside the cave. The three slowly turn their heads toward the cave and their smiles fade.

ENDING STATE: the curtain and the fur sleeping hides are burning inside the cave; the three crouch by the fire pit staring at the cave, smiles gone; the two fire sticks still lie on the ground beside the pit. TI no longer has her blanket and CHIEF BO no longer has his club.

SOUND: No speech, no narration, no music. Only natural sound effects: happy wordless sighs, a soft thump as the blanket lands, a wooden clunk as the club lands, a big whoosh as the flames jump, and crackling fire that grows louder.

NEGATIVES: no photorealism, no 3D rendering, no extra characters, no duplicate characters, no duplicate props, no extra limbs, no changes to hair, faces or clothing, no visible words, letters, numbers, subtitles, captions, speech bubbles, logos or watermarks, no generated speech, no background music.
```

### Đoạn 3 — "Thêm nữa" (bản gốc, đã thay bằng v2 ở trên)

```text
OUTPUT: One 8-second 2D animated clip, 16:9 landscape. Source 3 of 4. All 8 seconds will be used.

DRAWING STYLE: Crude hand-drawn 2D cartoon animation on a subtle paper texture. Irregular thick black outlines, characters with white-filled round heads, thin black stick limbs, simple expressive cartoon eyes, eyebrows and mouths, and animal-hide clothing. Earthy ochre and brown prehistoric scenery with small warm fire accents. Flat 2D drawing, no 3D shading. Identical character design, constant line weight and strict temporal consistency throughout.

CHARACTERS (exactly three people in this clip, no one else):
- UG, a young adult man: tall and skinny stick body, white-filled round head, three spiky black hair tufts on top of his head, one thick continuous black unibrow, a small gap in his front teeth, a short spotted leopard-hide tunic worn over one shoulder.
- CHIEF BO, an elderly man: short and heavy with a big round belly, white-filled round bald head wearing a headband made of small bones, a bushy gray beard, a long dark-brown bear-hide cloak.
- TI, a small child about half the height of an adult: white-filled round head with one short black topknot ponytail on top, small round eyes, a short tan animal-hide dress.

LOCATION AND LAYOUT: The mouth of a rocky cave at night, seen from the side. Left half of the frame: the cave interior with a pile of fur sleeping hides on the floor and a hanging animal-hide curtain at the cave entrance. Center: a small stone-ringed fire pit on the ground just right of the curtain. Right half: a snowy rocky plain under a cold blue-gray night sky with falling snow. Keep the cave on the left and the snow on the right.

PALETTE: earthy ochre and brown rock, cold blue-gray night and snow, and warm orange fire that grows larger and brighter through the clip.

OPENING STATE: Wide shot. All three crouch around a cheerful campfire in the fire pit, warming their hands. CHIEF BO holds a knobby wooden club, TI has a fur blanket around her shoulders, and two wooden fire sticks lie on the ground beside the fire pit.

TIMED ACTION:
[0.0-2.5s] TI pulls the fur blanket off her shoulders and tosses it into the fire. The flames jump higher. All three grin.
[2.5-4.5s] CHIEF BO tosses his knobby club into the fire. The flames shoot up tall and bright.
[4.5-6.5s] The tall flames lick the hanging hide curtain at the cave entrance and the curtain catches fire. The three keep smiling with their eyes closed, not noticing.
[6.5-8.0s] The fire spreads from the curtain onto the fur sleeping hides inside the cave. The three slowly turn their heads toward the cave and their smiles fade.

ENDING STATE: the curtain and the fur sleeping hides are burning inside the cave; the three crouch by the fire pit staring at the cave, smiles gone; the two fire sticks still lie on the ground beside the pit. TI no longer has her blanket and CHIEF BO no longer has his club.

SOUND: No speech, no narration, no music. Only natural sound effects: a soft thump as the blanket lands, a wooden clunk as the club lands, a big whoosh as the flames jump, and crackling fire that grows louder.

NEGATIVES: no photorealism, no 3D rendering, no extra characters, no duplicate characters, no duplicate props, no extra limbs, no changes to hair, faces or clothing, no visible words, letters, numbers, subtitles, captions, speech bubbles, logos or watermarks, no generated speech, no background music.
```

### Đoạn 4 — "Không còn nhà" (giữ 0–7s → phim 23–30s)

```text
OUTPUT: One 8-second 2D animated clip, 16:9 landscape. Source 4 of 4. The first 7 seconds will be used.

DRAWING STYLE: Crude hand-drawn 2D cartoon animation on a subtle paper texture. Irregular thick black outlines, characters with white-filled round heads, thin black stick limbs, simple expressive cartoon eyes, eyebrows and mouths, and animal-hide clothing. Earthy ochre and brown prehistoric scenery with small warm fire accents. Flat 2D drawing, no 3D shading. Identical character design, constant line weight and strict temporal consistency throughout.

CHARACTERS (exactly three people in this clip, no one else):
- UG, a young adult man: tall and skinny stick body, white-filled round head, three spiky black hair tufts on top of his head, one thick continuous black unibrow, a small gap in his front teeth, a short spotted leopard-hide tunic worn over one shoulder.
- CHIEF BO, an elderly man: short and heavy with a big round belly, white-filled round bald head wearing a headband made of small bones, a bushy gray beard, a long dark-brown bear-hide cloak.
- TI, a small child about half the height of an adult: white-filled round head with one short black topknot ponytail on top, small round eyes, a short tan animal-hide dress.

LOCATION AND LAYOUT: The mouth of a rocky cave at night, seen from the side. Left half of the frame: the cave, now completely on fire, glowing bright orange from inside. Center: a small stone-ringed fire pit on the ground. Right half: a snowy rocky plain under a cold blue-gray night sky with falling snow. Keep the cave on the left and the snow on the right.

PALETTE: earthy ochre and brown rock, cold blue-gray night and snow, and a huge warm orange blaze filling the cave that lights the characters from the left.

OPENING STATE: Wide shot, a few moments after the previous scene. The three stand side by side on the snow just right of the fire pit, facing left toward the burning cave. TI has no blanket and CHIEF BO has no club. Two wooden fire sticks lie on the ground at their feet beside the fire pit.

TIMED ACTION:
[0.0-2.5s] Flames roar inside the cave. The three stand completely still with blank deadpan faces, only blinking, while snow falls around them.
[2.5-4.5s] All three sit down in the snow facing the burning cave, stretch their hands toward the blaze and smile contentedly, enjoying the warmth.
[4.5-6.5s] TI picks up the two fire sticks from the ground and starts rubbing them together. UG and CHIEF BO see this, their eyes bulge in horror, and they both lunge and snatch the sticks from her hands.
[6.5-8.0s] UG hugs both sticks tightly to his chest while CHIEF BO holds TI back; all three sit in the glow of the burning cave.

ENDING STATE: the three sitting in the snow in front of the burning cave, UG clutching both fire sticks to his chest.

SOUND: No speech, no narration, no music. Only natural sound effects: loud steady crackling fire, soft wind, crunching snow as they sit, quick wooden rubbing, and a fast scuffle as the sticks are snatched.

NEGATIVES: no photorealism, no 3D rendering, no extra characters, no duplicate characters, no duplicate props, no extra limbs, no changes to hair, faces or clothing, no visible words, letters, numbers, subtitles, captions, speech bubbles, logos or watermarks, no generated speech, no background music.
```

---

## 3. Hướng dẫn ghép phim

| Phim | Nguồn / đoạn giữ | Mối nối với cảnh sau |
|---|---|---|
| 0–7,5s | Đoạn 1, 0–7,5s | Đốm lửa nhỏ trong hố, Ục quỳ cầm que → Đoạn 2 mở đúng trạng thái này |
| 7,5–15s | Đoạn 2, 0–7,5s | Ba người sưởi quanh lửa, que nằm cạnh hố → Đoạn 3 mở đúng trạng thái này |
| 15–23s | Đoạn 3, 0–8s | **Nhảy thời gian có chủ đích**: từ "ba người nhìn hang cháy" sang "ba người đã lùi ra đứng trên tuyết". Cắt thẳng, giữ hang bên trái, tuyết bên phải |
| 23–30s | Đoạn 4, 0–7s | Kết thúc phim; bỏ 1 giây đuôi |

- Nếu công cụ cho dùng ảnh khung đầu: lấy **khung cuối đã giữ** của Đoạn 1 làm khung đầu Đoạn 2, và của Đoạn 2 làm khung đầu Đoạn 3. Đoạn 4 không cần (vì có nhảy thời gian).
- Xem từng mối nối ở tốc độ bình thường; kiểm tra nhân vật giữ nguyên tóc, mặt, quần áo; que củi, chăn, gậy ở đúng chỗ.

## 4. Âm thanh (làm riêng, đặt trên dòng thời gian phim)

### Lời dẫn — một file liền, một giọng

Giọng: nam trưởng thành, giọng Bắc, trầm ấm trong, kể tỉnh bơ, nhịp đều, thu sát micro không vang. Không đổi giọng theo cảnh.

| Vào lúc | Câu |
|---|---|
| 0,3s | Ngày xửa ngày xưa, phát minh vĩ đại nhất của loài người bắt đầu từ… |
| 5,2s | …hai que củi. |
| 8,0s | Lần đầu tiên, cả bộ lạc được sưởi ấm. Ục thành người hùng. |
| 15,3s | Nhưng ấm rồi lại muốn ấm hơn. Lửa to thêm. To thêm nữa… |
| 23–26s | (im lặng) |
| 26,0s | Đêm đó, cả bộ lạc ấm nhất từ trước tới nay. Chỉ có điều… không còn nhà. |

Thời điểm là mục tiêu; chỉnh hình theo nhịp đọc thật, không cắt chữ hay tăng tốc giọng.

### Nhạc
Trống gỗ khô và lắc xương, thưa. Một bản liền suốt 0–23s, dồn dần ở 15–23s, **tắt hẳn ở 23,0s**. Một tiếng trống trầm ở khoảng 29s khi kết.

### Tiếng động
Giữ tiếng động sạch từ video sinh ra nếu dùng được (gió, cọ que, "phụt" ~5s, reo hò, "vù" khi lửa bùng, lửa lách tách). Nếu video có lẫn nhạc hoặc tiếng nói, tắt tiếng gốc và dựng lại tiếng động.

### Phụ đề tiếng Việt (một dòng, mép dưới)
Theo đúng câu lời dẫn ở trên, căn theo giọng đọc thật sau khi thu.

## 5. Thiết lập và bước tiếp

- Nền tảng gợi ý: Google Flow (mẫu A gốc làm ở đây). Độ dài 8 giây, 16:9 là **mục tiêu chưa kiểm tra**.
- Ảnh tham chiếu nhân vật: không bắt buộc. Nếu muốn nhân vật ổn định hơn, có thể làm ảnh ba góc trước rồi đính kèm vào mọi đoạn.
- Tự làm: dán từng prompt vào công cụ tạo video, rồi ghép theo mục 3–4.
- Nhờ Claude làm: mở Google Flow trong trình duyệt tích hợp, kiểm tra model, đăng nhập, credit; thử 1–2 đoạn ở độ phân giải thấp nhất sau khi bạn đồng ý chi phí.
