<p align="center">
  <img src="../assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="logo">
</p>

# Google Cloud Translation 設定指南

最後更新日期：2026 年 12 月 13 日

Eng-Track 提供自動翻譯功能，讓你在建立字卡時，可以省去另外開啟翻譯網站、查詢單字及複製翻譯結果的步驟。

這項功能由 Google Cloud Translation 提供翻譯服務，需要使用者自行申請 API 金鑰。

如果你只打算手動建立字卡及練習拼字，便無須申請任何 Google Cloud 服務。

## 目錄

1. [關於翻譯費用及每月額度](#1-關於翻譯費用及每月額度)
2. [Eng-Track 如何使用自動翻譯](#2-eng-track-如何使用自動翻譯)
3. [在 Eng-Track 中設定自動翻譯](#3-在-eng-track-中設定自動翻譯)
4. [建立 Google Cloud 專案及啟用翻譯服務](#4-建立-google-cloud-專案及啟用翻譯服務)
5. [建立及限制 API 金鑰](#5-建立及限制-api-金鑰)
6. [查詢 Google 翻譯配額及費用](#6-查詢-google-翻譯配額及費用)
7. [管理及停用 API 金鑰](#7-管理及停用-api-金鑰)

## 1. 關於翻譯費用及每月額度

Eng-Track 本身免費提供使用。

自動翻譯則需要使用 Google Cloud Translation，這是一項由 Google 提供及管理的第三方服務，使用時可能產生費用。

### 為甚麼 Eng-Track 設有每月翻譯上限？

為了方便使用者管理自己的翻譯使用量，減少在不知情的情況下大量提交翻譯要求的機會，開發者在 Eng-Track 中額外加入了每月翻譯上限功能。

預設上限為每月 2,000 個單字。

這個數字由 Eng-Track 的開發者自行設定，使用者可以按照自己的需要調整。

**Eng-Track 的每月翻譯上限與 Google 的免費額度及收費標準沒有直接關係。**

例如，如果你將每月上限設定為 1,000 個單字，並在本月成功翻譯了 100 個單字，Eng-Track 便會顯示：

```text
每月翻譯上限：1,000 個單字
本月已使用：    100 個單字
本月剩餘額度：  900 個單字
```

這代表 Eng-Track 在本月仍允許你透過這台裝置翻譯 900 個單字。

這並不代表 Google 仍然可以免費為你翻譯 900 個單字。

### Eng-Track 如何計算使用量？

單字翻譯與批次翻譯共用同一個本機額度。

每次成功取得一個單字的翻譯結果，便會扣除一個單字的額度。

即使你在收到翻譯結果後放棄建立字卡，該次翻譯仍會計入使用量。

手動建立字卡、修改已有的翻譯內容及進行拼字小考，均不會消耗翻譯額度。

每月額度按照裝置上的日曆月份重新計算。

### 這項功能有甚麼限制？

Eng-Track 只能記錄本機成功取得的翻譯結果，無法得知：

- 你的 Google 帳戶還剩下多少免費額度。
- 其他裝置或應用程式的翻譯使用量。
- Google 實際收到及計費的所有翻譯要求。
- 你的 Google Cloud 帳戶目前產生了多少費用。

即使程式因網路中斷而未能收到翻譯結果，已送出的要求仍有可能被 Google 處理及計費。

因此，本機翻譯上限只能協助你管理使用量，無法保證最高帳單金額。

關於 Google 的免費額度、收費方式及帳單查詢，請參閱[第 6 節](#6-查詢-google-翻譯配額及費用)。

## 2. Eng-Track 如何使用自動翻譯

平常使用翻譯網站時，你可能會先開啟網頁、輸入單字，再將查詢結果複製到自己的筆記中。

透過 API，Eng-Track 可以代你完成這些步驟。

### 甚麼是 API？

API（Application Programming Interface，應用程式介面）是一種讓不同程式互相溝通的方式。

在 Eng-Track 中，當你選擇自動翻譯並確認送出單字後，程式會向 Google Cloud Translation 提交翻譯要求，再將取得的翻譯結果填入字卡的「小考前提示」。

整個過程可以在終端機中完成。

### 甚麼是 API 金鑰？

API 金鑰（API Key）是一組由 Google 產生的識別碼，用來辨識翻譯要求所屬的 Google Cloud 專案。

有了這組金鑰，Eng-Track 便可以使用你所申請的翻譯服務。

你只需要完成一次設定，之後建立字卡時便無須每次重新輸入金鑰。

### 自動翻譯的運作方式

假設你希望將英文單字 `lantern` 翻譯成繁體中文。

1. 你在 Eng-Track 中輸入 `lantern`。
2. Eng-Track 使用你提供的 API 金鑰，向 Google Cloud Translation 提交翻譯要求。
3. Google Cloud Translation 回傳翻譯結果，例如 `燈籠`。
4. Eng-Track 將 `燈籠` 作為字卡的小考前提示。
5. 你可以保留、補充或修改翻譯結果，再完成字卡。

你也可以透過 TXT 檔案，一次提交多個單字建立字卡。

### 關於翻譯品質及隱私

所有自動翻譯結果均由 Google Cloud Translation 提供。

同一個單字在不同語境下可能有多種意思，自動翻譯的結果未必符合你的學習需要。

Eng-Track 不會另外核實翻譯內容，也不保證其準確性、完整性或適用性。

建議你自行檢視翻譯結果，並按照需要作出修訂。

使用自動翻譯時，你提交的單字及翻譯語言設定會傳送至 Google。請避免提交機密或敏感的個人資料。

## 3. 在 Eng-Track 中設定自動翻譯

在 Eng-Track 的「設定」中，你可以管理以下項目。

| 設定項目 | 預設值 |
| --- | --- |
| Google Cloud Translation API 金鑰 | 尚未設定 |
| 翻譯來源語言 | 英文（`en`） |
| 翻譯目標語言 | 繁體中文（`zh-TW`） |
| 每月翻譯單字上限 | 2,000 個單字 |

你可以先設定翻譯語言及每月上限，再決定是否申請 API 金鑰。

### 設定翻譯語言及上限

進入「設定」 → 「3. 翻譯語言」，設定原文及譯文語言。

進入「設定」 → 「4. 每月單字上限」，設定本機每月翻譯額度，
可設定範圍為 1 至 9,999 個單字。

調整上限不會重設本月已使用的額度。

按照畫面提示設定來源語言、目標語言及每月翻譯上限。

常用的語言代碼如下。

| 語言 | 代碼 |
| --- | --- |
| 英文 | `en` |
| 繁體中文 | `zh-TW` |
| 簡體中文 | `zh-CN` |
| 日文 | `ja` |
| 韓文 | `ko` |
| 法文 | `fr` |
| 德文 | `de` |
| 西班牙文 | `es` |

其他支援的語言及代碼請參閱 [Google Cloud Translation 語言支援清單](https://cloud.google.com/translate/docs/languages)。

翻譯語言與程式介面語言可以分別設定。

例如，你可以使用繁體中文介面，將日文單字翻譯成英文。

### 新增 API 金鑰

如果你已經取得 Google Cloud Translation API 金鑰，可以直接進行以下操作。

1. 進入「設定」。
2. 選擇「Google Cloud Translation API 金鑰」。
3. 選擇「新增金鑰」。
4. 貼上你的 API 金鑰。
5. 按 Enter，等待驗證完成。

輸入金鑰時，畫面不會顯示金鑰內容。

驗證成功後，Eng-Track 會將金鑰儲存在本機。

至此，你便可以使用單字翻譯及批次翻譯功能。

如果你尚未取得 API 金鑰，請繼續閱讀第 4 及第 5 節，完成申請後再回到這裡。

### 測試翻譯

建議先使用單一單字測試連線，再進行大量翻譯。

1. 返回首頁。
2. 進入「建立字卡」。
3. 選擇自動翻譯單一單字。
4. 確認翻譯方向及剩餘額度。
5. 輸入一個尚未建立字卡的單字。
6. 確認送出翻譯要求。

如果成功取得翻譯結果，便表示 Eng-Track 已經可以使用你的翻譯服務。

其他字卡操作方式請參閱 [Eng-Track 使用手冊](UserGuide.md)。

---

> [!IMPORTANT]
> 以下章節涉及 Google Cloud 的網站及第三方服務。
>
> Eng-Track 為獨立開發的應用程式，與 Google 並無合作、贊助或隸屬關係。
>
> 本指南僅供參考，內容依據上述更新日期所能取得的資訊整理。Google 可能隨時更改網站介面、操作流程、服務條款、收費方式及免費額度。本指南不保證持續更新，亦不保證所列網址及操作步驟日後仍然適用。
>
> 使用者應自行確認 Google 最新的服務條款及收費標準，妥善保管 API 金鑰，並管理自己的使用量及帳單。
>
> 在適用法律允許的範圍內，開發者不對因參考本指南或使用第三方服務而產生的額外費用、金鑰外洩、翻譯錯誤、服務中斷或其他損失承擔責任。

## 4. 建立 Google Cloud 專案及啟用翻譯服務

開始前，請準備一個 Google 帳戶，並確認電腦可以連接網際網路。

### 建立專案

Google Cloud 透過專案（Project）管理不同的服務、API 金鑰及使用配額。

建議為 Eng-Track 建立一個獨立的專案，方便日後管理及查詢使用情況。

開啟 [Google Cloud 專案管理頁面](https://console.cloud.google.com/cloud-resource-manager)。

1. 登入 Google 帳戶。
2. 選擇「建立專案」（Create Project）。
3. 輸入專案名稱，例如 `Eng-Track`。
4. 填寫其他必要資料。
5. 選擇「建立」（Create）。
6. 等待專案建立完成。

如果你已有合適的 Google Cloud 專案，也可以直接使用。

> [!TIP]
> Google Cloud 控制台上方設有專案選擇器。
>
> 每次開啟新的設定頁面時，請先確認目前選取的是同一個專案，以免將翻譯服務及 API 金鑰分別設定在不同的專案中。

### 啟用帳單功能

Google Cloud Translation 要求專案啟用帳單功能，即使你只打算使用免費額度，也可能需要提供付款資料。

開啟 [Google Cloud 帳單管理頁面](https://console.cloud.google.com/billing)。

1. 建立帳單帳戶，或選擇已有的帳單帳戶。
2. 按照 Google 的要求完成身分及付款資料驗證。
3. 將帳單帳戶連結至剛才建立的專案。

提供付款資料前，請先閱讀 [Google Cloud Translation 收費標準](https://cloud.google.com/translate/pricing)。

如果你不希望提供付款資料或承擔可能產生的費用，可以在此停止設定，繼續使用 Eng-Track 的離線功能。

### 啟用翻譯服務

Eng-Track 使用的服務為 **Cloud Translation API**，採用支援 API 金鑰驗證的 Basic（v2）版本。

開啟 [Cloud Translation API](https://console.cloud.google.com/apis/library/translate.googleapis.com)。

你也可以從 Google Cloud 控制台依序進入：

**API 和服務 → 程式庫 → Cloud Translation API**

1. 確認目前選取的專案。
2. 確認服務名稱為 Cloud Translation API。
3. 選擇「啟用」（Enable）。
4. 等待服務啟用完成。

如果頁面顯示「管理」（Manage），通常表示該服務已經啟用。

### 如何確認選對了服務？

Google 提供多種翻譯及人工智慧服務。

| 服務 | 用途 |
| --- | --- |
| Google Translate | 透過網站或應用程式翻譯文字。 |
| Gemini API | 使用 Google 的生成式人工智慧模型。 |
| Cloud Translation API | 讓應用程式自動提交文字並取得翻譯。 |

Eng-Track 需要的是第三項，其服務識別名稱為：

```text
translate.googleapis.com
```

無須另外申請 Gemini API、Google AI Studio 金鑰或 OAuth 用戶端。

## 5. 建立及限制 API 金鑰

開啟 [Google Cloud 憑證管理頁面](https://console.cloud.google.com/apis/credentials)。

你也可以從控制台依序進入：

**API 和服務 → 憑證（Credentials）**

### 建立金鑰

1. 選擇「建立憑證」（Create credentials）。
2. 選擇「API 金鑰」（API key）。
3. 如有名稱欄位，可以輸入 `Eng-Track Translation`，方便日後辨識。
4. 按照以下說明設定金鑰限制。
5. 完成後選擇「建立」或「儲存」。
6. 複製產生的 API 金鑰並妥善保存。

Eng-Track 使用一般 API 金鑰即可，無須勾選透過服務帳戶進行驗證的選項。

如果金鑰已經建立，可以在憑證頁面的 API 金鑰清單中選取該金鑰，再修改以下設定。

### 設定金鑰限制

Google Cloud 提供兩種不同的金鑰限制。

| 設定項目 | 用途 |
| --- | --- |
| 應用程式限制（Application restrictions） | 限制哪些來源可以使用這把金鑰。 |
| API 限制（API restrictions） | 限制這把金鑰可以使用哪些 Google 服務。 |

#### 應用程式限制

Eng-Track 是在個人電腦的終端機中執行的程式。

如果你有固定的對外 IP 位址，可以考慮使用 IP 位址限制。

如果你經常在不同的網路環境下使用電腦，例如家中、學校或圖書館，IP 位址可能會隨之改變。

在沒有合適的應用程式限制時，可以選擇「無」（None），並設定下一項 API 限制。

請注意，選擇「無」代表任何取得這把金鑰的人，都可能從其他裝置使用它。

#### API 限制

建議將金鑰的使用範圍限制在翻譯服務。

1. 找到「API 限制」（API restrictions）。
2. 選擇「限制金鑰」（Restrict key）。
3. 展開 API 選擇清單。
4. 搜尋 `Cloud Translation API`。
5. 僅勾選 Cloud Translation API。
6. 確認選擇並儲存。

如果清單中找不到 Cloud Translation API，請返回第 4 節，確認已在同一個專案中啟用翻譯服務。

### 設定範例

以下是一般個人電腦在沒有固定對外 IP 位址時，可以採用的設定。

| 設定項目 | 選擇 |
| --- | --- |
| 金鑰名稱 | Eng-Track Translation |
| 應用程式限制 | 無 |
| API 限制 | 限制金鑰 |
| 允許使用的 API | Cloud Translation API |

儲存後，設定可能需要一段時間才會生效。

API 限制可以減少金鑰被用於其他 Google 服務的風險，但無法阻止他人使用外洩的金鑰提交翻譯要求。

### 完成設定

回到憑證管理頁面，便可以查看已經建立的金鑰。

如需再次複製金鑰，可以尋找「顯示金鑰」（Show key）的選項。

取得金鑰後，請返回[第 3 節](#3-在-eng-track-中設定自動翻譯)，將金鑰加入 Eng-Track 並測試翻譯功能。

### 如果金鑰驗證失敗

請檢查以下項目。

- API 金鑰是否完整複製。
- 金鑰是否仍然有效。
- 專案是否已啟用帳單功能。
- Cloud Translation API 是否已啟用。
- 金鑰限制是否允許使用 Cloud Translation API。
- 目前的網路環境是否符合應用程式限制。
- 網際網路連線是否正常。

如果剛剛更改了 Google Cloud 的設定，可以稍後再試。

## 6. 查詢 Google 翻譯配額及費用

Google Cloud 的服務配額、免費折抵及實際帳單，分別可以在不同的頁面中查詢。

| 查詢目的 | 頁面 |
| --- | --- |
| 每日允許提交多少字元？ | [配額](https://console.cloud.google.com/apis/api/translate.googleapis.com/quotas) |
| Google 目前如何收費？ | [收費標準](https://cloud.google.com/translate/pricing) |
| 我的帳戶實際產生了多少費用？ | [帳單報表](https://console.cloud.google.com/billing/reports) |

### 查詢每日翻譯配額

開啟 [Cloud Translation API 配額頁面](https://console.cloud.google.com/apis/api/translate.googleapis.com/quotas)。

你也可以從控制台依序進入：

**API 和服務 → 已啟用的 API 和服務 → Cloud Translation API → 配額與系統限制**

由於頁面可能列出許多不同用途的配額，可以在篩選器中輸入以下文字。

```text
characters per day
```

尋找一般翻譯模型的每日字元配額，名稱可能顯示為：

```text
v2 and v3 general model characters per day
```

找到後，查看以下欄位。

| 欄位 | 意義 |
| --- | --- |
| 值（Value） | 目前設定的使用上限。 |
| 目前使用量（Current usage） | 該配額週期內已記錄的使用量。 |
| 無限制（Unlimited） | 該項配額沒有設定固定上限。 |

> [!WARNING]
> 「無限制」代表該項每日使用量沒有設定固定上限，並不代表可以無限免費翻譯。

如果希望降低每日使用量，可以選取該項配額，查看是否提供「編輯配額」（Edit quotas）的功能。

每日配額按照太平洋時間午夜重設。

詳細資料請參閱 [Google Cloud Translation 配額及限制](https://cloud.google.com/translate/quotas)。

### 查詢免費額度及收費標準

截至本指南更新日期，Google 公布的一般神經機器翻譯（NMT）文字翻譯收費資料如下。

| 每月使用量 | 收費方式 |
| --- | --- |
| 首 500,000 個字元 | 透過每月 10 美元的額度折抵 |
| 超出部分 | 按 Google 適用的收費標準計算 |

上述數字僅供參考。Google 可能調整或取消免費額度，亦可能更改適用條件。

請以 [Google Cloud Translation 最新收費標準](https://cloud.google.com/translate/pricing) 為準。

### 字元與單字的差別

Google 的一般文字翻譯服務按照字元計算使用量，Eng-Track 則按照單字計算。

| 單字 | Google 輸入字元數 | Eng-Track 單字數 |
| --- | ---: | ---: |
| `cat` | 3 | 1 |
| `study` | 5 | 1 |
| `pencil` | 6 | 1 |
| `lantern` | 7 | 1 |
| `studying` | 8 | 1 |
| `international` | 13 | 1 |
| 合計 | 42 | 6 |

假設每個單字平均有十個字元，每月翻譯 2,000 個單字，估計提交的文字量為：

```text
2,000 個單字 × 10 個字元 = 20,000 個字元
```

這個算式只能用來估算文字量。

其他應用程式的使用量、重複提交的翻譯要求、共用帳單帳戶的其他專案及適用的折抵條件，都可能影響實際費用。

### 查詢實際帳單

開啟 [Google Cloud 帳單報表](https://console.cloud.google.com/billing/reports)。

1. 選擇與專案連結的帳單帳戶。
2. 進入「報表」（Reports）。
3. 選擇要查詢的日期範圍，例如本月。
4. 在專案篩選器中選擇 Eng-Track 所使用的專案。
5. 在服務篩選器中選擇翻譯服務。
6. 查看使用費用及適用的折抵金額。

如果同一個帳單帳戶連結了多個專案，也可以取消專案篩選，查看整個帳戶的費用。

帳單資料可能需要一段時間才會更新。剛完成翻譯後顯示的零元帳單，未必代表該次要求沒有產生費用。

## 7. 管理及停用 API 金鑰

### 保管金鑰

Eng-Track 將 API 金鑰以純文字形式儲存在專案資料夾中的以下檔案。

```text
.env
```

請妥善保管這個檔案，避免將 API 金鑰包含在以下內容中。

- 公開的 Git 儲存庫。
- 螢幕截圖。
- 聊天訊息。
- 公開的錯誤回報。
- 線上除錯工具。
- 分享給其他人的專案壓縮檔。

Eng-Track 的字卡匯出功能不會包含 API 金鑰。

### 更換金鑰

如果需要更換目前使用的金鑰：

1. 在 Google Cloud 建立新的 API 金鑰。
2. 按照第 5 節設定金鑰限制。
3. 回到 Eng-Track 的「設定」。
4. 選擇「Google Cloud Translation API 金鑰」。
5. 選擇「更換金鑰」。
6. 輸入新的金鑰並完成驗證。
7. 確認翻譯功能正常後，刪除已經不再需要的舊金鑰。

如果新金鑰驗證失敗，Eng-Track 會保留原有的金鑰。

### 金鑰外洩

如果懷疑金鑰已經外洩，請立即採取以下措施。

1. 開啟 [Google Cloud 憑證管理頁面](https://console.cloud.google.com/apis/credentials)。
2. 找到並撤銷或刪除外洩的金鑰。
3. 查看近期使用量及帳單。
4. 如有需要，重新建立及設定新的金鑰。

即使已經刪除公開顯示金鑰的訊息、圖片或程式碼，其他人仍可能持有先前複製的金鑰。

### 停止使用自動翻譯

你可以按照自己的需要，選擇以下操作。

| 操作 | 位置 | 效果 |
| --- | --- | --- |
| 移除本機金鑰 | Eng-Track 設定 | 移除儲存在本機的金鑰。 |
| 刪除 API 金鑰 | [Google Cloud 憑證](https://console.cloud.google.com/apis/credentials) | 使該金鑰無法繼續使用。 |
| 停用翻譯服務 | [Cloud Translation API](https://console.cloud.google.com/apis/library/translate.googleapis.com) | 停止該專案使用翻譯服務。 |
| 管理帳單帳戶 | [Google Cloud 帳單](https://console.cloud.google.com/billing) | 查看其他服務及尚未結清的費用。 |

刪除金鑰或停用服務前，請確認沒有其他應用程式正在使用它們。

在 Eng-Track 中移除金鑰或刪除 Eng-Track 程式，均不會自動撤銷 Google Cloud 中的金鑰、關閉帳單帳戶或取消已經產生的費用。

停止使用自動翻譯後，既有的字卡、關聯字及小考紀錄仍然可以繼續使用。

---

[返回 Eng-Track 使用手冊](UserGuide.md)