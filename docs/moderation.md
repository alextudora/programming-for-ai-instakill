# Week 9 moderation

The default is `SPAM_FILTER=classifier`. The specialist RoBERTa model is small enough to run on CPU, has a fixed binary decision rule (`LABEL_1` at 0.5), and does not interpret post text as instructions. It also avoids making a local LLM request for every new post. The LLM filter remains selectable for comparison and returns a category and short reason. `/moderation/check` runs both independently.

## Measurements

The Week 9 notebook's fixed test posts and SMS sample should be run on the demonstration laptop with the chosen local model. Record the notebook's post-set precision, recall and F1, median milliseconds per post, and specialist parameter count/model size here before presenting results. These machine- and model-dependent numbers are not available from the source notebook alone, so none are fabricated in this report.

| Filter | Quality on lab posts | Median latency | Model memory/size |
|---|---|---|---|
| `mshenoda/roberta-spam` | Fill from `posts_table` | Fill from `posts_table` | 125M parameters (not resident-memory measurement); about 500 MB download per lab description |
| Local LLM (`LLM_MODEL`) | Fill from `posts_table` | Fill from `posts_table` | Record the selected model and runtime memory |

If the active filter is unavailable, times out, is missing, or returns an invalid answer, the post is still saved as `unchecked`. Existing posts are never automatically hidden or removed, and the feed/search ranking remains unchanged. Seeded rows are `unchecked` and do not invoke either model.

Post text is sent as a user message under a fixed system instruction. The model's only accepted response is validated data (a constrained tool call for rewrites or schema-validated JSON for LLM moderation); it has no tools that can read or mutate account data, posts, or application state. This guarantees an injected post can affect only its own verdict or returned suggestion, not other users' data or application actions.

Known limitation: neither filter is robust to obfuscated or novel spam that differs from its learned patterns; the specialist was trained on message spam and can miss social engagement bait or flag benign promotional language.
