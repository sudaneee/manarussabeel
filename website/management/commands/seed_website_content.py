"""
One-time seed of the public site's starting copy into PageSection/
ContentBlock rows. Every word is editable afterwards from the Superadmin
Console (Website -> Page Text / Content Cards).

Deliberately NOT wired into reset_demo_data: this is real site content the
school will edit going forward, not demo/test data to be wiped on request.
Safe to re-run (get_or_create, only fills in rows that don't exist yet).
"""

from django.core.management.base import BaseCommand

from website.models import ContentBlock, PageSection

SECTIONS = [
    dict(key='home_welcome', page='home', label='Homepage — Welcome Intro',
         eyebrow='Welcome', heading='Raising Carriers of the Qur\'an',
         body="Manarus Sabeel School for Memorization of the Glorious Qur'an is a "
              'Tahfeez school in Suleja, Niger State. We help children, youth and women memorize the Qur\'an '
              'with correct Tajweed, understand what they recite, and live by it.'),
    dict(key='home_moral', page='home', label='Homepage — Character',
         eyebrow='Tarbiyah & Character', heading='Memorization That Shows in Character',
         body="Our motto, read, reflect, act, then invite others, guides every "
              'halaqah. Alongside memorization, students learn adab, discipline and respect, so the Qur\'an '
              'they carry shows in how they live.'),
    dict(key='home_parent_portal', page='home', label='Homepage — Parent Partnership',
         eyebrow='Parent Partnership', heading='Follow Your Child\'s Hifz Journey',
         body='The Parent Portal shows how far your child has memorized, their daily recitation records, '
              'attendance, results and fees, all in one place.'),
    dict(key='about_who_we_are', page='about', label='About — Who We Are',
         eyebrow='Who We Are', heading='A School Devoted to the Book of Allah',
         body="Manarus Sabeel is a school for the memorization of the Glorious Qur'an, located at No. 5 Yarima "
              'Dalhatu Crescent, off Chaza Road, Suleja, Niger State.\n'
              'We run five Tahfeez sections (Children, Fast Track, Evening, Weekend and Women), so that '
              'anyone who wants to carry the Qur\'an in their heart has a path that fits their age and schedule.'),
]

BLOCKS = {
    ('home', 'why_choose_us'): [
        ('fa-solid fa-book-quran', 'Complete Hifz', 'A structured path through all 30 ajzaa\', with daily new lessons and constant revision.'),
        ('fa-solid fa-microphone-lines', 'Sound Tajweed', 'Every student is taught to recite correctly, letter by letter, from the very start.'),
        ('fa-solid fa-chart-line', 'Tracked Progress', 'Teachers record each day\'s recitation, and parents can follow it in the portal.'),
        ('fa-solid fa-hands-holding-child', 'Tarbiyah', 'Adab, discipline and good character are taught alongside memorization.'),
    ],
    ('home', 'levels'): [
        ('fa-solid fa-child-reaching', 'Children Tahfeez (CTS)', 'A 3–4 year full memorization programme for children.'),
        ('fa-solid fa-bolt', 'Fast Track Tahfeez (FTT)', 'An intensive 1–2 year programme for dedicated students.'),
        ('fa-solid fa-moon', 'Evening Tahfeez (ES)', 'Evening classes for pupils and working adults.'),
        ('fa-solid fa-calendar-week', 'Weekend Tahfeez', 'Saturday and Sunday classes for busy learners.'),
        ('fa-solid fa-person-dress', 'Women Tahfeez', 'A dedicated, separate section for women.'),
    ],
    ('home', 'facilities'): [],
    ('home', 'character'): [
        ('fa-solid fa-book-open-reader', 'Read & Reflect', 'Recite correctly, and understand what is recited.'),
        ('fa-solid fa-hand-holding-heart', 'Act & Invite', 'Live by the Qur\'an, and invite others to it.'),
    ],
    ('about', 'stats'): [
        ('fa-solid fa-layer-group', '5 Tahfeez Sections', 'Children, Fast Track, Evening, Weekend and Women.'),
        ('fa-solid fa-chalkboard-user', 'Dedicated Teachers', 'Huffaz who teach with care and patience.'),
        ('fa-solid fa-user-graduate', 'Huffaz Graduated', 'Students who have completed the whole Qur\'an.'),
        ('fa-solid fa-people-roof', 'Boys, Girls & Women', 'Separate arrangements for male and female students.'),
    ],
    ('about', 'mission_vision'): [
        ('fa-solid fa-bullseye', 'Our Mission', 'To help every student memorize the Glorious Qur\'an with correct Tajweed and understanding, and to raise them upon its teachings.'),
        ('fa-solid fa-eye', 'Our Vision', 'A generation of huffaz who are a light (manar) on the path (sabeel) for their families and communities.'),
        ('fa-solid fa-star', 'Our Motto', "Read, reflect, act, then invite others: the Qur'an learned, understood, lived and shared."),
    ],
    ('about', 'philosophy'): [
        ('fa-solid fa-book-quran', 'Sabaq: New Lesson', 'Each day the student memorizes a new portion and recites it to the teacher.'),
        ('fa-solid fa-rotate', 'Sabqi: Recent Revision', 'Recently memorized pages are revised daily so they become firm.'),
        ('fa-solid fa-repeat', 'Manzil: Long Revision', 'Older portions are revised on a rotation so nothing memorized is lost.'),
        ('fa-solid fa-microphone-lines', 'Tajweed First', 'Correct pronunciation and the rules of recitation come before speed.'),
        ('fa-solid fa-handshake', 'Parent Partnership', 'Parents follow their child\'s daily progress through the online portal.'),
        ('fa-solid fa-award', 'Assessment & Khatm', 'Regular tests on each juz\', and a graduation ceremony on completing the Qur\'an.'),
    ],
    ('facilities', 'facilities'): [
        ('fa-solid fa-people-group', 'Halaqah Classes', 'Small study circles so each student recites to the teacher every day.'),
        ('fa-solid fa-mosque', 'Prayer Area', 'Students pray together at the appointed times.'),
        ('fa-solid fa-venus-mars', 'Separate Sections', 'Separate arrangements for boys, girls and women.'),
        ('fa-solid fa-shield-halved', 'Safe Compound', 'A secure, walled school compound.'),
        ('fa-solid fa-shirt', 'School Uniform', 'Distinct uniforms for each section.'),
        ('fa-solid fa-laptop', 'Online Portal', 'Progress, results, attendance and fees online for parents.'),
    ],
    ('facilities', 'activities'): [
        ('fa-solid fa-trophy', 'Recitation Competitions', 'Musabaqah competitions that build confidence and excellence.'),
        ('fa-solid fa-graduation-cap', 'Khatm Ceremonies', 'Celebrating students who complete the memorization of the Qur\'an.'),
        ('fa-solid fa-microphone', 'Lectures & Gatherings', 'Regular talks by scholars for students and parents.'),
        ('fa-solid fa-language', 'Arabic Language', 'Building understanding of the language of the Qur\'an.'),
        ('fa-solid fa-scroll', 'Islamic Studies', 'Tawheed, Fiqh, Hadith and Seerah at each student\'s level.'),
        ('fa-solid fa-heart', 'Adab & Akhlaq', 'Manners and character, taught and modelled every day.'),
    ],
    ('academics', 'levels'): [
        ('fa-solid fa-child-reaching', 'Children Tahfeez Section (CTS)', 'Our main programme for children: full memorization of the Qur\'an over 3–4 years, with Tajweed, Arabic and Islamic studies.'),
        ('fa-solid fa-bolt', 'Fast Track Tahfeez (FTT)', 'An intensive programme that aims to complete memorization in 1–2 years, for students who can give it their full focus.'),
        ('fa-solid fa-moon', 'Evening Tahfeez Section (ES)', 'Evening classes for pupils who attend other schools during the day and for working adults.'),
        ('fa-solid fa-calendar-week', 'Weekend Tahfeez Section', 'Classes on Saturdays and Sundays for learners who are busy during the week.'),
        ('fa-solid fa-person-dress', 'Women Tahfeez Section', 'A dedicated section for women, taught separately, at a pace that suits them.'),
    ],
    ('academics', 'calendar'): [
        ('fa-solid fa-calendar-days', 'School Calendar', 'Three terms per session, each ending with a memorization and Tajweed assessment.'),
        ('fa-solid fa-person-chalkboard', 'Daily Routine', 'New lesson (sabaq), recent revision (sabqi) and long revision (manzil) every day, recited to the teacher.'),
        ('fa-solid fa-clipboard-check', 'Assessment', 'Continuous assessment plus end-of-term tests, with results and memorization progress on the report card.'),
    ],
}


class Command(BaseCommand):
    help = 'One-time seed of the site copy that used to be hardcoded in templates, into PageSection/ContentBlock.'

    def handle(self, *args, **options):
        section_count = 0
        for data in SECTIONS:
            _, created = PageSection.objects.get_or_create(key=data['key'], defaults=data)
            section_count += created

        block_count = 0
        for (page, section), cards in BLOCKS.items():
            for order, (icon, title, description) in enumerate(cards, start=1):
                _, created = ContentBlock.objects.get_or_create(
                    page=page, section=section, title=title,
                    defaults={'icon': icon, 'description': description, 'order': order},
                )
                block_count += created

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {section_count} new page section(s) and {block_count} new content block(s) '
            f'(already-existing rows left untouched).'
        ))
