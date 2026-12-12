# Changelog

## 0.1.1 — Marketplace packaging / HA 2027.2 preparation

- Rename internal `self.group` to `self.setting_group` to avoid Home Assistant reserved `Entity.group` collision.
- Preserve existing integration domain, config entry version, and entity unique-ID format.
- Replace installation-specific LAN addresses in source defaults and translations with a generic example.
- Add `hacs.json`, repository documentation, a changelog, `.gitignore`, and manifest GitHub links.

## 0.1.0

- First standalone ZIP distribution, exposing advanced HT-NT5 settings.
