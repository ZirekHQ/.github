# Decision records

Decisions that bind more than one ZirekHQ repository. Each record says what was decided, why, and what it rules out.
A repository's own design choices stay in that repository, for example in eDeng's
[`docs/design.md`](https://github.com/ZirekHQ/eDeng/blob/main/docs/design.md).

| No. | Decision | Status |
| --- | --- | --- |
| [0001](0001-record-org-decisions-here.md) | Record org-wide decisions here | Accepted |
| [0002](0002-nothing-derived-from-espeak.md) | Nothing derived from eSpeak outside the bridge | Accepted |
| [0003](0003-edeng-licence-mpl-2.0.md) | eDeng is MPL-2.0 | Accepted, in progress |
| [0004](0004-espeak-ng-oxide-is-a-bridge.md) | espeak-ng-oxide is a bridge, retired per language | Accepted |
| [0005](0005-dengjen-holds-no-phoneme-code.md) | dengjen holds no phoneme code | Accepted, in progress |
| [0006](0006-kurmanji-clean-room.md) | Kurmanji is rebuilt clean-room | Accepted, in progress |
| [0007](0007-new-sound-sets-need-new-voices.md) | A new sound set needs new voices | Accepted |
| [0008](0008-one-owner-per-feature.md) | One repository owns each feature | Accepted |

## Writing a record

- Copy [`template.md`](template.md) to the next number.
- Keep it short. Link issues and pull requests instead of repeating them.
- A record is not edited after it is accepted, except its status line and links. To change a decision, write a new
  record that supersedes it and set the old one's status to "Superseded by NNNN".
- Update [`../architecture.md`](../architecture.md) and the rules in [`../../AGENTS.md`](../../AGENTS.md) in the same
  pull request.
