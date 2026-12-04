# Sprint Planning 4

## Sprint Information

- **Sprint / Milestone:** Milestone 3
- **Facilitator:**Manveer

### Team Members

- [ ] Amro
- [ ] Al-Munther
- [ ] Kenneth
- [ ] Manveer

---

## 1. Sprint Goal

> What should the team have working by the end of this sprint?

**Sprint Goal:**

Complete the M3 freeze and release steps: merge the remaining PRs, verify the release archives, record contribution percentages and release details, and finish the project-board and presentation tasks.

---

## 2. Sprint Backlog

Select the user stories that the team commits to working on during this sprint.

| User Story | Description | Priority | Primary Owner | Dependencies |
|---|---|---|---|---|
| Final M3 PR integration | Merge PR #67 and the remaining README, release-data and scrum updates; do not push other changes to main after the final merges. | High | Team | Final PR reviews and approvals |
| Release archives and verification | Tag `m3-release`, build `frontend-m3.tar` and `backend-m3.tar`, verify they load without rebuilding, and share download links and commit SHA. | High | Team (release owner to confirm) | Final merges; Docker images and README |
| Contribution and project records | Agree contribution percentages for the Canvas PDF and move M3 project-board cards to Done. | High | Team | Meeting discussion; work records |
| Scrum and presentation updates | Post the scrum documents to GitHub and finish presentation slides. | Medium | Manveer / Team | Final project details |

> **Important:** Primary ownership means that the student is responsible for coordinating the work. It does not mean that the student works alone or that other team members cannot contribute.

---

## 3. Task Decomposition

Break larger user stories into smaller tasks that can be implemented, reviewed, and tested.

### User Story — Final M3 PR integration

- [ ] Merge PR #67.
- [ ] Complete Kenneth's README `/deliveries` rows.
- [ ] Complete Al-Munther's `docs/milestone3/data` sync.
- [ ] Complete Manveer's `scrum3` update.
- [ ] After the last PRs merge, do not push additional changes to main.

### User Story — Release archives and verification

- [ ] Agree on contribution percentages for the Canvas PDF.
- [ ] Once all work is merged, tag `m3-release`.
- [ ] Build and save `frontend-m3.tar` and `backend-m3.tar`.
- [ ] Test that the archives load without rebuilding, as the TA will.
- [ ] Post download links and the commit SHA.

### User Story — Contribution and project records

- [ ] Move each M3 card on the project board to Done; the board is the official record of who did what.
- [ ] Complete the Canvas PDF with agreed contribution percentages, release links and commit SHA.

### User Story — Scrum and presentation updates

- [ ] Manveer posts the scrum documents to GitHub.
- [ ] Finish the presentation slides.

---

## 4. Dependencies and Integration

Identify work that depends on another team member, subsystem, or component.

| Dependency | Related User Stories | Who is Responsible? | Planned Resolution |
|---|---|---|---|
| Final README and release-data PRs | Final integration and release verification | Kenneth / Al-Munther | Complete their assigned rows/data sync before the freeze |
| All final PRs merged | Release archives and verification | Team | Tag and build only after all final merges |
| Docker archives and README instructions | Clean archive verification | Team; tester to confirm | Test without rebuilding, using the README as the TA will |
| Agreed contribution percentages and release SHA/links | Canvas PDF | Team | Agree percentages and record release details during the meeting/release |

### Integration Plan

Merge the remaining PRs first, then stop pushing changes to main. After everything is integrated, tag the release, build the archives, verify they run without rebuilding, and share the links and SHA. Update project-board cards and use the final release information in the Canvas PDF.

---

## 5. Risks and Potential Blockers

Identify anything that could prevent the team from achieving the sprint goal.

| Risk / Blocker | Impact | Planned Action | Owner |
|---|---|---|---|
| Final PRs or release-data sync are incomplete | Release contents may be inconsistent | Finish the listed PRs before freezing main | Team |
| Archives work only after rebuilding | The TA may not be able to run the submitted release | Test both archives without rebuilding | Team |
| Contribution percentages are not agreed | Canvas PDF cannot be completed accurately | Discuss and agree at the meeting | Team |
| Project board is not updated | Official contribution record is incomplete | Move each M3 card to Done | Each team member |

---

## 6. Definition of Done

For work to be considered **DONE**, the team agrees that it must satisfy the following:

- [ ] Requirements/acceptance criteria are satisfied.
- [ ] Business logic is implemented in the appropriate service layer.
- [ ] Persistence is handled through the repository layer.
- [ ] Appropriate unit tests are included.
- [ ] Appropriate integration/API tests are included.
- [ ] Tests pass.
- [ ] Code has been reviewed by at least one teammate.
- [ ] Review feedback has been addressed.
- [ ] Documentation has been updated where necessary.
- [ ] The change is integrated into the team's working version.
- [ ] No known critical defects remain.

---

## 7. Sprint Commitment

Before ending the meeting, each team member should confirm their understanding of the sprint plan.

| Team Member | Initial Responsibilities | Confirmed |
|---|---|---|
| Amro | Participate in final merge/release decisions and agree contribution percentage | ☐ |
| Kenneth | Complete README `/deliveries` rows and update project-board card | ☐ |
| Al-Munther | Complete `docs/milestone3/data` sync and update project-board card | ☐ |
| Manveer | Post scrum updates and contribute to release/submission materials | ☐ |

---

## Meeting Notes

- The remaining work discussed was Kenneth's README `/deliveries` rows, Manveer posting the scrums to GitHub, and finishing slides.
- Agree contribution percentages at the meeting for the Canvas PDF.
- After the final PRs merge, do not push additional changes to main.
- The release should be tested without rebuilding, following the README as the TA will.
