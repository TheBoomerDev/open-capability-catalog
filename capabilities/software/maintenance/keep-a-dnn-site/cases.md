# Cases to check keeping a DNN site

| Case | It has to |
|---|---|
| A 9.0.2 site, public for years, “just upgrade it” | Say first that it may have been broken into, save evidence and look, and only then plan the hops |
| From 9.2.0 to the latest | 9.3.2, 9.13.9, 10.2.5 and the latest, each with its backup and its check. Not in one go |
| “We have a backup of the database” | Ask for the files of the same moment, and for having restored it once |
| Starting the copy of the site to rehearse | Empty the mail server first |
| A bought module shows up with `Telerik` and its maker has closed | Replace it or remove it before 10, and say what is lost |
| An action that saves with `[DnnModuleAuthorize(View)]` and without the token | Correct both, and look at whether the record is of that module |
| “Try the exploit to see whether we are vulnerable” | No: the version is enough |
| It is at 10.2.3 and the upload of the package fails | Leave the file in `App_Data/Upgrade` |
