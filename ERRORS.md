# Routing errors

The July 31, 2025 cutoff leaves 19,936 later cases. The training script samples 30 misclassifications with random seed 42. These are comparisons of recorded and predicted labels, without independent adjudication.

- Eight credit reporting cases went to debt collection and three went the other way. Test whether asking about the desired outcome (correcting a report or stopping collection) helps reviewers.
- Four credit reporting cases went to credit card. Check whether card references describe an underlying account or the actual complaint.
- Two money transfer cases went to checking or savings. Ask which service initiated the disputed transfer.

Use the [held-out metrics](results.json) for overall performance. The error-only sample cannot estimate error rates. Evaluate follow-up questions on fresh cases before adoption.
