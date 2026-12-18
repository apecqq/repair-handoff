# Repair Handoff · 修好了，就能結案嗎？

A tiny Python debugging exercise built with Codex. Two repairs are marked complete. One failed its retest. Why did both tickets close?

兩張工單都勾選維修完成，其中一張複驗失敗，程式卻讓兩張都結案。試著只改一行，讓失敗的工單退回重修，同時保留正常結案的路徑。

## Try it · 動手試

Download and extract the repository, then open a terminal in the folder containing this README. Python 3.9+, standard library only. On Windows use `py -3` in place of `python3`. Review code before running it. Temporary folders are not security sandboxes.

解壓後進入本檔所在目錄。第一行預期失敗，請逐行執行。若要自己挑戰，先把 starter.py 複製為 practice.py，只修改副本，保留原始測試。

```sh
python3 verify.py starter
python3 replay.py
python3 audit.py
```

- **verify.py** reproduces the original bug. Expect exit code 1 on the starter.
- **replay.py** runs four versions in fresh folders. Exit 0 means all four behaved as expected, including the deliberate failures.
- **audit.py** checks the solution against the original tests and a 15 × 18 grid of JSON inputs. To try your own trusted solution, run `python3 audit.py --builder practice.py`. A solution can behave correctly without matching the reference file byte for byte.

## Rules · 工單規則

Apply the first matching rule. Only exact booleans and the lowercase strings below are valid.

| repaired | retest | Action |
|---|---|---|
| Invalid type or value in either field | 格式錯誤優先 | INVALID |
| False | pending / pass / fail | REPAIR 繼續維修 |
| True | pending | RETEST 等待複驗 |
| True | fail | REWORK 退回重修 |
| True | pass | CLOSE 結案 |

## Results · 兩個方向都要測

| Run | #5 fail | #6 pass | Score | Exit |
|---|---|---|---|---|
| Original 原版 | CLOSE ✗ | CLOSE | 9/10 | 1 |
| Fixed 修正 | REWORK | CLOSE | 10/10 | 0 |
| Restored 還原 | CLOSE ✗ | CLOSE | 9/10 | 1 |
| Always rework 一律退回 | REWORK | REWORK ✗ | 9/10 | 1 |

Python treats both "pass" and "fail" as true in a boolean context. After handling pending retests, compare the result explicitly with "pass". Case 5 catches false closures. Case 6 catches a fix that blocks every closure.

Python 會把非空字串當成真值，連「fail」也一樣。排除待複驗的工單後，要明確比對「pass」。只測第 5 例會漏掉一種錯誤修法，就是把所有工單都退回重修。

## Reuse the handoff · 重做這個練習

1. Give a builder just [starter.py](starter.py) and the rules. Ask for a one-line change in a copy. 實作者只改副本的一行判斷式。
2. Give a separate reviewer the candidate and the unchanged tests. Ask for the outputs of cases 5 and 6 before the fix, after it and after restoring the bug. 驗收者保留原始測試，記錄三輪結果。
3. Compare the [patch](fix.diff), [audit log](AUDIT.txt) and [four-run replay](REPLAY.txt). 核對差異、驗收紀錄與反例。

For this run, separate Codex agents implemented and checked the fix on the same platform. The reviewer had access to the reference solution. The candidate matched [ticket.py](ticket.py) after line-ending normalization. The recorded audit used the v0.2 ZIP and the builder's copy. The default local audit uses the extracted files and ticket.py.

同平台分工驗收，驗收者看過參考解答。CPython 3.12.16、Linux x86_64 實測 270 組輸入，涵蓋 6 組合法與 264 組無效輸入，已包含原來 10 例。未測其他作業系統。

This exercise uses fictional tickets. It does not control equipment or check timestamps, permissions, concurrent edits or whether a retest belongs to the latest repair. 本範例僅示範工單邏輯，不作為設備放行依據。
