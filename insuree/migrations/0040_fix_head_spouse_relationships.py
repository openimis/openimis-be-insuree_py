from django.db import migrations

RELATION_HEAD_OF_FAMILY = 1
RELATION_SPOUSE = 2


def fix_head_spouse_relationships(apps, schema_editor):
    """Corrige les ménages existants où un membre non-chef porte la relation 1.

    En Comores, la relation 1 (« Chef de ménage ») est réservée au chef de
    ménage et la relation 2 (« Conjoint ») au conjoint. Pour chaque famille
    valide dont un membre non-chef a encore Relationship = 1, ce membre est
    passé à 2 et IsHead est remis à False. Si le chef d'une de ces familles
    est enregistré en 2, il est remis à 1 et IsHead à True.
    """
    Family = apps.get_model("insuree", "Family")
    Insuree = apps.get_model("insuree", "Insuree")

    family_heads = dict(
        Family.objects.filter(validity_to__isnull=True).values_list("id", "head_insuree_id")
    )
    members_to_fix = []
    heads_to_fix = set()
    affected_families = set()

    invalid_members = Insuree.objects.filter(
        validity_to__isnull=True,
        relationship_id=RELATION_HEAD_OF_FAMILY,
    ).values_list("id", "family_id")

    for insuree_id, family_id in invalid_members.iterator():
        head_id = family_heads.get(family_id)
        if not head_id or head_id == insuree_id:
            continue
        members_to_fix.append(insuree_id)
        heads_to_fix.add(head_id)
        affected_families.add(family_id)

    if members_to_fix:
        Insuree.objects.filter(pk__in=members_to_fix).update(
            relationship_id=RELATION_SPOUSE,
            head=False,
        )

    if affected_families:
        Insuree.objects.filter(
            validity_to__isnull=True,
            family_id__in=affected_families,
        ).exclude(pk__in=heads_to_fix).update(head=False)

    if heads_to_fix:
        Insuree.objects.filter(
            pk__in=heads_to_fix,
            validity_to__isnull=True,
            relationship_id=RELATION_SPOUSE,
        ).update(relationship_id=RELATION_HEAD_OF_FAMILY)
        Insuree.objects.filter(
            pk__in=heads_to_fix,
            validity_to__isnull=True,
        ).update(head=True)


class Migration(migrations.Migration):

    dependencies = [
        ("insuree", "0039_score_mapping"),
    ]

    operations = [
        migrations.RunPython(fix_head_spouse_relationships, migrations.RunPython.noop),
    ]
