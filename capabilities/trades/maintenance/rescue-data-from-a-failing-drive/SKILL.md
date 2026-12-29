---
name: rescue-data-from-a-failing-drive
description: "Rescues what is on a hard disk, SSD, USB stick, memory card or phone that is breaking down, without making it worse: when to switch it off, imaging it first, working on the image and when to hand it to a laboratory. Use it for a clicking disk, a RAW or unmountable drive, bad sectors, ddrescue, TestDisk, PhotoRec, deleted files or RAID."
---

# Rescue data from a failing drive

A dying drive can be read fewer times than one thinks. **One good copy, and every attempt on the copy.**

## 1. Before connecting it

Is there a backup, or a copy in the cloud? What is worth most: write the list. If losing it costs more than a laboratory, or it is evidence, it is switched off and it is not touched.

## 2. What it does

| Sign | What to do |
|---|---|
| It clicks, grinds or does not spin; it fell or got wet | Off, now. Not one more try. Laboratory. No freezer, no rice, no opening it |
| It appears, but slow or hanging; SMART with pending or reallocated sectors | Copy it with `ddrescue` before anything else |
| “It has to be formatted”, RAW | Neither format nor `chkdsk` or `fsck`: copy it and repair the copy |
| Deleted files on a disk or a card | Stop using it, copy it, look for them in the copy |
| Deleted on an SSD or a phone | They are usually wiped in minutes: look in the cloud and in backups first, and promise nothing |
| An SSD or a stick that is not even detected | The controller: laboratory |
| RAID | Number the disks and copy each one. Never rebuild it to “see whether it comes back” |
| Encrypted | Copy it whole. Without the key there is nothing to do: look for the key first |

## 3. The copy

Destination healthy and larger. Direct cable better than USB. Identify them by **serial number**, three times: swapping origin and destination destroys everything.

```bash
lsblk -o NAME,SIZE,MODEL,SERIAL
ddrescue -d -n  /dev/ORIGIN copy.img copy.map   # first, what reads well
ddrescue -d -r3 /dev/ORIGIN copy.img copy.map   # then insist on the rest
```

The map lets it stop and go on: always use it. If it begins to make noises or falls to a few KB/s, stop, let it cool and think whether it is worth more than your attempts.

## 4. On a copy of the copy

1. Mount it read-only. Perhaps that is enough.
2. Lost partition or table: TestDisk.
3. No file system: PhotoRec, by type of file. Names and folders are lost, so say it beforehand.
4. **Open** a sample of each type and age. A list of names is not a recovery.

## 5. Handing it over

On another disk, with three lists: recovered, damaged, lost. The failing one is not used again. What was seen is not talked about, and your copies are deleted on the day agreed. If signs of a serious crime appear, stop, do not open or copy more, and call the police.

Diagnosis and price before starting, and never “sure”. And before they leave: two copies in different places, one of them outside the house, tested by opening a file.
