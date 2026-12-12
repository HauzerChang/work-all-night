# S4:幀相依顯示底墊件(chunk400,rig_v57)

## 問題型
擺動件之間的楔形透明,同一圖層像素「某幀是封閉楔尖(該補)、別幀是開放區(補了 = 外漏殘影)」→ 常駐延伸件做不到兩全(v56 修剪後只能留 571px)。

## 解法
- 延伸像素**依需求幀分組**反推(`s4_tail_extend.py --frames`),每組拆成獨立 part(`s4_split_ext.py`),
  cfg `slot_vis` → setup 隱藏 + 該動畫 attachment timeline(step)只在需求幀顯示(`s4_rig_build_v2.py`)。
- 組內仍有外漏 → `s4_underlay_trim.py --base-empty --frames`(只看該組顯示幀)。
- 時窗內外漏 ≤12px,時窗外 0;Swish AC3p core Σ 668→409,234 共同閘 0 回歸。

## 教訓
1. **取樣時刻 = key 時刻的浮點陷阱**:key `round(i/12,4)=0.4167` > 渲染取樣 `dur*i/24=0.41667` → 該幀還沒開。key 一律提早 0.01s。
2. **時窗閘只驗取樣幀 → 必須密取樣**:24 幀閘全過,但 96 幀密取樣在 f05–f06 之間(t≈0.479)抓到 a 圍出新封閉孔 174px。
   時窗邊界要以密取樣決定(關在最後一個有益密幀之後);改 key 若不跨取樣時刻,24 幀渲染逐位元同 → 閘表不必重跑。
3. **名稱規則型評估器的隱性耦合**:`s4_rig_seam_carry.py` 用 regex `_under\d*$` 判底墊件;新名 `hair_under3a` 不匹配 → 被選為 hair_under 的「本體件」→ 天然分離縫不再 detach → 假回歸 95px。
   新件命名前 grep 各閘的名稱規則(`startswith('hair_under')`、`'_under' in`、regex)。
4. 時窗開關的「跳變」本身不新增可見內容:件只填原本會透明的楔,開/關瞬間 = v56 的楔出現/消失。
5. 原圖 L=0 且 setup 透明的楔(f13 x≈31)= 背景口袋變寬,不封(chunk399 教訓延續)。

## 限制 / 後續
- 時窗是為 Tail_Swish 現有曲線量身訂做;改動畫時長/曲線必須重算分組與時窗(build.sh 可重跑)。
- Cocos 端 attachment timeline 行為同 spine-ts(step),但混合(mix)切動畫時,隱藏件不受影響(setup 隱藏)。
