# Changelog

## 0.1.2 — Marketplace validation fixes

- Correct manifest key ordering and declare a minimum compatible version of python-songpal.
- Add integration category, repository license, and Home Assistant/HACS repository topics.
- No changes to Sony device control behavior or entity IDs.

## 0.1.1 — Marketplace packaging / HA 2027.2 preparation

- Rename internal `self.group` to `self.setting_group` to avoid Home Assistant reserved `Entity.group` collision.
- Preserve existing integration domain, config entry version, and entity unique-ID format.
- Replace installation-specific LAN addresses in source defaults and translations with a generic example.
- Add `hacs.json`, repository documentation, a changelog, `.gitignore`, and manifest GitHub links.

## 0.1.0

- First standalone ZIP distribution, exposing advanced HT-NT5 settings.
