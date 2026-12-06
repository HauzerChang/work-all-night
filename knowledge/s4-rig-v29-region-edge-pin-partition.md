# S4 rig_v29(chunk366):上層是 region 時直接綁其骨 + 窄件錨分區

## 1. 上層件是剛性 region → 不需 copy_from,直接 pts 錨綁上層的骨
- copy_from 是為了「上層是加權 mesh」;上層若是單骨 region(fox_ears@ears、head@head),它的權重場 = 該骨 100%,
  下層切邊 pts 直接 `{"bone": <上層骨>, "pts": ...}` 等價且更簡單。
- fox_ears|rest_head(四動畫 0.9–1.2)→ 0.15–0.20;head|hair_front_left(HT 1.34)→ 0.11。下層 AC8 不變、setup 差 0。

## 2. s_scale 敏感度:小 s 反而殘留
- s6/s5:slip 0.5–0.66(邊點只覆蓋 1–2 個頂點,mesh 格距 8 → 錨場被頂點間線性內插稀釋);s14/s12 最好。經驗:**s_scale ≥ 1.5 × grid**,
  但仍需小於到鄰角/其他切邊的距離(chunk365 s20 漏角教訓)。

## 3. 同一窄件兩個錨的 pts 要分區,不要重疊
- earrings 左緣綁 head(y153–167)、右緣 copy hfr(y160–188),8px 寬條內兩場互蓋;把 copy pts 限 y≥170 → head|ear 1.07/11px → 0.90/3px,
  hfr|ear 0.73/1 → 0.73/5(都 < minlen)→ AC11c(nat) 四動畫首次 0/0/0/0。仍有次像素 slip,屬計數閘下的殘留。
