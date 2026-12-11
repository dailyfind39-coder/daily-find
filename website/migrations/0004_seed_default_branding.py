from django.db import migrations


def create_default_branding(apps, schema_editor):
    apps.get_model("website", "SiteBranding").objects.get_or_create(pk=1)


def remove_default_branding(apps, schema_editor):
    apps.get_model("website", "SiteBranding").objects.filter(pk=1).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0003_sitebranding")]

    operations = [migrations.RunPython(create_default_branding, remove_default_branding)]
