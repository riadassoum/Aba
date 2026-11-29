Third-party Arabic libraries, used unchanged except for a few regular
expressions rewritten as raw strings (newer Python warns about them) and
unused modules left out:

pyarabic 0.6.15 by Taha Zerrouki (GPL) - https://github.com/linuxscout/pyarabic
  araby.py, araby_const.py, stack.py
libqutrub 1.2.4.1 by Taha Zerrouki (GPL) - https://github.com/linuxscout/libqutrub
  Qutrub, the Arabic verb conjugator. The command-line scripts were left out.

They are imported through abaAcademy.arabic_lab.qutrub, which adds this
folder to the import path.

sunfish by Thomas Ahle and contributors (GPL-3.0) - https://github.com/thomasahle/sunfish
  The classic chess engine, sunfish.py, unchanged; its UCI loop is not used.

Rawi, the diacritizer of Fasih by Riad Assoum - https://github.com/riadassoum/fasih (rawi/)
  rawi_fasih.onnx and vocab.json: Rawi v3 by TigreGotico (Apache-2.0), fine-tuned for Fasih (see Fasih's
  tools/rawi_ft); rawi_host.c and rawi_host.exe: Fasih's helper that runs the model in its own process;
  onnxruntime.dll, onnxruntime_providers_shared.dll and msvcp140.dll: ONNX Runtime (MIT, ONNXRUNTIME-LICENSE.txt)
  with the Microsoft C++ runtime it needs, exactly as Fasih ships them. Used through abaAcademy.arabic_lab.rawi.

Barq (برق), PlanetBlindTech's tashkeel engine by Shamseddin (GPL-3.0-or-later) - https://github.com/PlanetBlindTech/barq (barq/)
  PlanetBlindTech's release of November 28, 2026, the same model as in Fasih 2.0: windows/barq.dll, models/barq.tash,
  the C++ source (cpp/, without the Android bridge and the command-line tool), README.md and LICENSE, unchanged.
  Used through abaAcademy.arabic_lab.barq.

The libraries of Taha Zerrouki's Mishkal project that the word analyser and the collocations dictionary
need, as published on PyPI and bundled unchanged: qalsadi 0.5.1 (morphological analyzer),
arramooz-pysqlite 0.4.2 (dictionary), maskouk-pysqlite 0.1 (collocations), naftawayh 0.4 (word tagger),
tashaphyne 0.3.6 (stemmer), alyahmor 0.2 (affixes), Arabic-Stopwords 0.4.3, all by Taha Zerrouki and
contributors (GPL); pickledb 1.6 (BSD), aiofiles (Apache-2.0), codernitydb3 0.6.0 (Apache-2.0) and six (MIT).
PyArabic is the complete package. Mishkal itself is no longer bundled: Rawi replaced it as the diacritizer.
From naftawayh, two Python 2 helper scripts that nothing imports (create_verbstamp.py, ar_ctype.py) were left out.

Two mechanical changes were made to the bundled libraries, neither of which changes what they do:
- Backslashes in a few ordinary (non-raw) string literals of pyarabic, maskouk, naftawayh and tashaphyne were
  doubled (for example "\\w" for "\w" in regular expressions), giving the same strings without the invalid-escape
  warnings newer Python versions print, and that will become errors later.
- arramooz and qalsadi looked for their dictionaries under sys.prefix when running inside a frozen (py2exe or
  PyInstaller) program; the academy keeps those files next to the code in every build, so that branch is disabled.
