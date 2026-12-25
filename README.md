# Rules or model?

You have the text of a shop receipt and want two things from it: the total, and the items with their prices. Do you need a language model for that, or are 35 lines of plain rules enough? I tried both on the same 100 receipts, once, when the rules and the instruction for the model were final.

**Result, 26 December 2026: the model is better at the total. At the items the rules are a little ahead, and that could be chance.**

| 100 receipts, 246 items | Rules | Model |
|---|---|---|
| Total right | 82 | **92** |
| Total wrong | **5** | 8 |
| Total not found | 13 | 0 |
| Items right | **206** | 192 |
| Items wrong | **72** | 81 |
| Items not found | **40** | 54 |
| Whole receipt right | 50 | 56 |
| Time for one receipt | 0.1 ms | 12 s, the longest 42 s |

An item is right when its name and its price are right. A wrong item is a line that is not in the truth, so right and wrong together can be more than 246. A whole receipt is right when the total and all items are.

How sure is that? If both were equally good, luck alone would give a lead like the one with the totals in 2 of 100 tests, like the one with the items in 5 of 100, and like the one with whole receipts in 33 of 100. So 56 against 50 proves nothing.

**What makes this easier than real life:** it is not the photo. People had already picked the lines that matter, without the name and address of the shop, and only a few words are misread.

## Three receipts

| Receipt | Truth | Rules | Model |
|---|---|---|---|
| `... NET SALES 160000 / TAX 16000 / AMOUNT DUE 176000` | 176000 | no total: they look for the word | 176000 |
| `ICED TT 20,000 / ICED GT 22,000 / CASH 42,000` | no total | no total | 42000: it takes the cash that was paid |
| `1 Lemon Tea (L) 25.000 / 1 Extra Jelly Lychee 5.000 / TOTAL 30.000` | 1 item | 2 items | 2 items |

- **When the rules miss a total, they mostly leave it empty. The model nearly always gives an amount.** On the five receipts without a total, the rules left four empty. The model gave an amount for four.
- The third receipt shows how strict the count is: in the data the jelly is an extra of the drink above it and no item of its own. Both lose points there. Of the wrong items, 29 of 72 (rules) and 38 of 81 (model) have the right price and another name.

## Use both, and a person

A person looks at a receipt when the two don't agree. This was decided before the results were known.

| 100 receipts | |
|---|---|
| They agree, nobody looks | 44 |
| of these 44, the answer is wrong | 4 |
| They don't agree, a person looks | 56 |

The model's answer is also checked without the rules: each name has to stand somewhere in the text, and each amount has to be one of its numbers. If not, the model gets one more try, then a person looks. That caught 1 receipt of 100. It can't catch a real number in the wrong place, such as the cash taken for the total.

## How it was done

- **Data:** [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2), receipts from Indonesia. `prepare.py` puts the words back into lines and leaves out what the data says about them.
- **Rules** (`rules.py`): the total stands beside the word "total", the items stand above it.
- **Model** (`model.py`): Qwen3-4B, on my own computer with llama.cpp. No account, no fee, and no receipt leaves the computer. It can only answer in one form: a list of items and a total.
- **Which receipts for what:** rules and four versions of the instruction were written with the first 20 receipts of the validation part. The other 80 chose the version (`prompts/4.txt`). Then nothing was changed any more, and the 100 receipts of the test part were opened and used once. One thing was not perfect: before the rules were final, I had seen the score of an earlier version on all 100 validation receipts, and the text of two of the 80.
- **Time:** the graphics card (GTX 1660 Ti) ran at 300 instead of 2,100 MHz. A healthy one is faster.

The wording of the instruction changed a lot. On the 80 receipts:

| Version | Items right, of 185 | Items wrong | Totals right, of 80 |
|---|---|---|---|
| 1: short | 86 | 198 | 76 |
| 2: what is no item, what is no total | 144 | 109 | 62 |
| 3: sizes belong to the name, one example | 129 | 93 | 78 |
| 4: the count can stand behind the name | 142 | 78 | 78 |
| Rules | 150 | 53 | 73 |

## Run it

Python 3.12 or newer, nothing to install.

```
python report.py      # all numbers above, from the saved answers. The rules are run again.
python test_all.py
```

With the model: start [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) (b13368 here) with [Qwen3-4B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-4B-GGUF) (2.5 GB), then ask again:

```
llama-server -m Qwen3-4B-Q4_K_M.gguf --port 8099 -ngl all -c 4096 -np 1
python compare.py test 4 0 99
```

## What it does not show

Other languages, long bills, raw text from a photo, a larger model. And 100 receipts are few. The receipts are public since 2019, so the model may have met them in its training. That would help it, not the rules.

Built with the help of AI coding tools. The code is under the MIT license. `validation.json` and `test.json` are made from CORD v2 by NAVER CLOVA ([Park et al., 2019](https://openreview.net/forum?id=SJl3z659UH)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); lines were put together, and only items and totals kept.
