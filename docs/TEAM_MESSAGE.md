# What I fixed before M1

guys i pulled all 3 branches together and there were a few things that would make the project not run after merging so i fixed them locally. i did not push anything.

main basically only had the tiny readme, so none of the regression/classification/clustering work would be in the submitted zip if we zipped main as it was. classification was the only open PR too.

the main problems were:

- every branch had a different folder style, including folders that only differ by capital letters like `Features` and `features`. this breaks when we merge on windows.
- classification had a path like `C:\Users\DELL\...`, so it only worked on that one pc.
- classification combined train and test before one hot encoding. even if it did not use the labels, the test data was still helping decide the columns, so that is leakage.
- the old classification script called its 20% split a test set and reported it already. for M1 we need a validation split and we need to leave the real final test locked until M2.
- regression removed ADR values using the 99th percentile calculated before splitting. that lets the full data influence cleaning, so i changed it to a fixed explained rule.
- clustering had 2 different feature/preprocessing versions. one version included stuff like assigned room, booking changes and waiting-list days even though those happen later. the cleaned version uses only booking-time fields.
- the dataset was copied twice, pycache and `.idea` files were committed, and each task wrote outputs in a different place.
- there was no command that another person could run from the repo root and no proper setup/run instructions.

now everything uses the same `main.py`, same `data/H2.csv`, same lowercase `src` folders and same `outputs` folder. paths are relative so it should run on any pc. the commands are in the readme.

before anyone pushes, please check the report contribution list and add student IDs. the exact commands are in `docs/HOW_TO_PUSH.md`. easiest way is one integration PR because all the old branch commits and names still stay in the history. after that each person goes back to their own task branch, merges the new main, and only pushes their own files. nobody needs to force push anything.
