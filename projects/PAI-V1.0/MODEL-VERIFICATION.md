# PAI｜模型來源複驗 2026-12-02

原公開網頁讀取失敗，不代表模型不存在。直接讀取Hugging Face模型庫已核實 [NLLB V3](https://huggingface.co/ILRDF/nllb-600m-formosan-all-finetune-v3)，公開、非gated，庫更新時間2026-11-18T10:36:54Z；讀取README，列出模型權重model.safetensors（2,461,608,288 bytes）及作者推論程式formosan_translate.py；[官方翻譯Space](https://huggingface.co/spaces/ILRDF/formosan-translation/blob/main/app.py) 原始碼預設V3、明確列卑南四方言及雙向翻譯。V2的added_tokens.json亦已核對四方言。

方言：南王 pyu_Nanw、知本 pyu_Zhib、建和 pyu_Jian、西群 pyu_Xiqu；繁中 zho_Hant。V3模型卡支援雙向、byte fallback、42方言，需依作者tokenizer載入方式；長文先分句。V3優先，V2備選；Chatterbox及Whisper方案不變。

模型作者四方言句子測試BLEU（族→中／中→族）：南王51.35／50.36、知本58.80／44.02、建和56.61／47.60、西群58.69／46.81。這是作者測試非本站結果，BLEU不是正確率，長段落與跨領域品質仍有限。

本次只確認模型來源、文件及檔案清單，未下載完整權重、未推論、未付費、未部署。保留PAI所有96工項與32驗收為PENDING；實際revision/hash、合法用途、各方言人審、成本、運行環境及正式驗收仍必要。此複驗覆蓋前一提交中「V3未核實」的舊狀態，原歷史由Git保留。
