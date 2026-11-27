from django.db import migrations


DETAILS = {
    "Kuku wa Mayai": {
        "purpose": (
            "The egg chicken project gives students a real setting to learn "
            "animal care, daily routines and small-scale enterprise."
        ),
        "benefits": (
            "Students look after the birds, collect eggs, record production "
            "and learn how a school project is managed from day to day."
        ),
        "economy": (
            "Eggs are used in the school and sold by the tray to generate "
            "income for feed and other learning activities."
        ),
        "student_impact": (
            "Learners gain practical poultry skills, confidence and a clear "
            "link between classroom learning and real work."
        ),
    },
    "Kilimo cha Nyanya": {
        "purpose": (
            "The tomato farm helps students practise crop production and "
            "understand how food reaches the school kitchen."
        ),
        "benefits": (
            "Students prepare the land, plant, water and harvest tomatoes "
            "while learning about nutrition and teamwork."
        ),
        "economy": (
            "Tomatoes are sold by the kilo and also used in school meals, "
            "reducing costs and supporting project funds."
        ),
        "student_impact": (
            "The project builds patience, responsibility and practical "
            "agricultural skills that learners can use in daily life."
        ),
    },
    "Ufugaji wa Nguruwe": {
        "purpose": (
            "Pig farming teaches students careful animal management, hygiene "
            "and the basics of livestock enterprise."
        ),
        "benefits": (
            "Learners take part in feeding, cleaning and health checks while "
            "seeing how disciplined routines support healthy animals."
        ),
        "economy": (
            "Livestock products provide income for the school and help cover "
            "the cost of animal care and project expansion."
        ),
        "student_impact": (
            "Students develop reliability, animal-care skills and an "
            "understanding of how small enterprises can support a community."
        ),
    },
    "Kilimo cha Biringanya": {
        "purpose": (
            "The eggplant garden gives learners hands-on experience in "
            "vegetable growing and school nutrition."
        ),
        "benefits": (
            "Students learn planting, watering, harvesting and sharing "
            "produce responsibly within the school community."
        ),
        "economy": (
            "Vegetables supply the school kitchen and any surplus is sold "
            "locally to support the project."
        ),
        "student_impact": (
            "The activity encourages patience, cooperation and practical "
            "knowledge of healthy food production."
        ),
    },
    "Kilimo cha Spinachi": {
        "purpose": (
            "The spinach garden supports nutrition education and shows "
            "students how small plots can contribute to healthy meals."
        ),
        "benefits": (
            "Learners care for the garden and see the connection between "
            "healthy vegetables and their own well-being."
        ),
        "economy": (
            "Spinach is used in school meals, improving nutrition while "
            "reducing the cost of food supplies."
        ),
        "student_impact": (
            "Students gain basic gardening skills and a stronger sense of "
            "responsibility for their shared environment."
        ),
    },
    "Ufugaji wa Ng'ombe": {
        "purpose": (
            "The school cattle project teaches students about dairy, animal "
            "welfare and long-term care of livestock."
        ),
        "benefits": (
            "Learners help with feeding and milking routines and understand "
            "how consistent care supports productivity."
        ),
        "economy": (
            "Milk is used by the school and surplus sales provide funds for "
            "student activities and animal care."
        ),
        "student_impact": (
            "The project builds discipline, patience and practical skills "
            "that help young people become more self-reliant."
        ),
    },
}


def seed_project_details(apps, schema_editor):
    SchoolProject = apps.get_model("school", "SchoolProject")
    for name, values in DETAILS.items():
        SchoolProject.objects.filter(name=name).update(**values)


class Migration(migrations.Migration):
    dependencies = [
        ("school", "0003_schoolproject_benefits_schoolproject_economy_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_project_details, migrations.RunPython.noop),
    ]
