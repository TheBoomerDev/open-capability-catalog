---
name: keep-a-dnn-site
description: "Keeps, upgrades and extends a website made with DNN (DotNetNuke), the .NET content manager: says how exposed an old version is, plans the upgrade hop by hop with a way back, finds the modules that will break, and writes modules and Web API actions that only do what their user may. Use it with an old DNN site, before going to DNN 10, or to write or review a DNN module (DotNetNuke, Telerik, SqlDataProvider, DnnApiController)."
---

# Keep, upgrade and extend a DNN site

Checked against the code of DNN 10.5.0 and the documentation of its community, 30 December 2026. Look at the [releases](https://github.com/dnnsoftware/Dnn.Platform/releases) first: the last hop moves.

## 1. How exposed is it?

The version is in the last row of the table `Version` (`Major`, `Minor`, `Build`) and in the properties of `bin/DotNetNuke.dll`.

| It has | What is known |
|---|---|
| Less than 9.1.1 | A cookie runs code on the server (CVE-2017-9822). It is on the CISA list of holes in use, also for ransomware |
| `bin/Telerik.Web.UI.dll` before 2020.1.114 | Old holes that upload files and run code (CVE-2017-11317, CVE-2019-18935), on the same list |
| Less than 10.1.1 | Anybody uploads files and writes over images (CVE-2025-64095). Who cannot go to 10 yet has the patch in 9.13.10 |
| Less than 10.5.0 | “Critical” fixes, whose details come out about thirty days after the version. Do not wait for them |

A site that has been on the Internet with one of the first two **may already have somebody inside**. Save evidence and look before upgrading (`respond-and-learn-from-incidents`): an upgrade does not take anybody out. Do not try the attack to find out; the version is enough.

## 2. Hop by hop

| From | To | Before that hop |
|---|---|---|
| 7.4.2 | 8.0.4 | |
| 8.0.4 | 9.1.1 | |
| 9.1.1 | 9.3.2 | 9.2 dropped the calls marked as old in 7: update the modules |
| 9.3.2 | 9.13.9 | .NET Framework 4.7.2. Take Telerik out here, while it is still your choice |
| 9.13.9 | 10.2.5 | .NET Framework 4.8 and SQL Server 2017. The Telerik of DNN goes, and whatever used it breaks |
| 10.2.5 | The latest | |

Between two rows, go first to the next one that is listed: from 9.2.0, to 9.3.2. For older ones, the [whole table](https://docs.dnncommunity.org/content/getting-started/setup/upgrades/suggested-upgrade-path/index.html). 9.13.10 is not a stop on the way.

- **Starting below 10.2.0**: `AutoUpgrade` to `false` in `web.config`, or the first visitor starts it. `app_offline.htm`, the backup, the unblocked `…_Upgrade.zip` over the site, `app_offline.htm` away, and `/Install/UpgradeWizard.aspx` as a superuser.
- **Starting at 10.2.0 or above**: upload the `…_Install.zip` in *Settings > Servers > System Info > Upgrades*. In 10.2.3 the upload fails: leave the file in `App_Data/Upgrade`.

Rules:

1. **First on a copy.** Before starting it, empty the mail server in the host settings and in those of each portal: its scheduled tasks write to real people.
2. **The way back is files and database of the same moment.** Going back is emptying the folder and restoring both, never putting the files on top. Try it once before you need it.
3. After each hop: the new row in `Version`, `Portals/_default/Logs/InstallerLog<date>.resources`, the event log, and the same list of pages before and after (`compare-page-signals`).
4. A hop that fails is gone back on. It is not repaired in production.

## 3. What will break

- **Telerik**: `grep -l Telerik bin/*.dll`, or `findstr /m Telerik bin\*.dll`. Leave out those of DNN and Telerik: each one left is a module that needs a new version or a replacement.
- **Your modules**: compile them against the `DotNetNuke.*` packages of the version you are going to. The compiler names each old call, what replaces it and the version in which it goes; 10.5.0 marks 665. Do not look for them by reading.
- **Bought modules**: ask their maker for the one for 10 before the first hop. One without a maker is replaced or removed.

## 4. A module of your own

- For something new, SPA (your JavaScript and a Web API) or MVC (Razor). The [official samples](https://github.com/dnnsoftware/Dnn.Platform/tree/develop/DNN%20Platform/Modules/Samples) serve for the shape, not for the permissions: in the SPA one, whoever can see the module can delete a contact.
- Ask for services in the constructor, registered in an `IDnnStartup`, instead of `Something.Instance`.
- Compile against the oldest version you support and say it in the manifest: `<dependency type="CoreVersion">`.
- Each change of the tables, in the script of its version (`01.02.00.SqlDataProvider`), with `{databaseOwner}{objectQualifier}` before every name, and one that uninstalls. A published script is not edited: whoever has it will not run it again. Parameters always; no filter of DNN makes up for them.
- Try the package on a clean site and over the previous version. For several at once or from continuous integration, Bulk Install and its client, `dotnet tool install DotNetNuke.BulkInstall`.

## 5. Every action of the Web API

| It has to check | With | Without it |
|---|---|---|
| Who | `[DnnModuleAuthorize(AccessLevel = SecurityAccessLevel.Edit)]` or `[DnnAuthorize]` | Only superusers get in: it works for you and for nobody else |
| From which module | `[SupportedModules("Company.Module")]` | Whoever edits any other module uses that permission on yours |
| From your page | `[ValidateAntiForgeryToken]` on everything that writes | Another site writes with your user's session |
| **That the record is of that module** | Filter by `ActiveModule.ModuleID` or `PortalSettings.PortalId` in the query | Changing a number changes the data of others |

There is no attribute for the last one. In August 2026 DNN published a case of its own: the owner of a group could change another.

## 6. Stay or leave

DNN 10 runs on .NET Framework 4.8, so on Windows. Leaving is a migration, not one more hop (`migrate-and-retire`). Compare them with figures: hops and modules to redo, against pages, users, data and forms to move.
