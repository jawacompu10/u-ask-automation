from dynaconf import Dynaconf


settings = Dynaconf(
    envvar_prefix=False,
    settings_files=["settings.toml", ".secrets.toml"],
)

# `envvar_prefix` = export envvars with `export DYNACONF_FOO=bar`.
# `settings_files` = Load these files in the order.


def get_home_url():
    base_url = settings.base_url
    locale = settings.locale
    return f"{base_url}/{locale}/uask"


setattr(settings, "home_url", get_home_url())
