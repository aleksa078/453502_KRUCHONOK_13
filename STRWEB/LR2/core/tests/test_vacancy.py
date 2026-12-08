"""Регрессии CSS-лабораторной и формы отклика на вакансию."""
from django.test import TestCase
from django.urls import reverse

from core.models import Vacancy
from core.vacancy_application import VacancyApplication


class VacancyApplicationTests(TestCase):
    def setUp(self):
        self.vacancy = Vacancy.objects.create(
            title='Риэлтер',
            description='Подбор и сопровождение сделок',
            salary_from=1500,
            is_active=True,
        )

    def test_vacancy_list_contains_real_application_link(self):
        response = self.client.get(reverse('vacancies'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('vacancy_apply', args=[self.vacancy.pk]))
        self.assertContains(response, 'Откликнуться')

    def test_apply_get_and_post_without_javascript(self):
        url = reverse('vacancy_apply', args=[self.vacancy.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'csrfmiddlewaretoken')

        response = self.client.post(url, {
            'full_name': 'Иван Петров',
            'email': 'petrov@example.com',
            'phone': '+375 (29) 111-22-33',
            'cover_letter': 'Прошу рассмотреть мою кандидатуру.',
            'consent': 'on',
        })
        self.assertRedirects(response, reverse('vacancies'))
        self.assertEqual(VacancyApplication.objects.count(), 1)
        self.assertEqual(VacancyApplication.objects.first().vacancy, self.vacancy)

    def test_consent_is_required(self):
        response = self.client.post(reverse('vacancy_apply', args=[self.vacancy.pk]), {
            'full_name': 'Иван Петров',
            'email': 'petrov@example.com',
            'cover_letter': 'Текст',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(VacancyApplication.objects.count(), 0)

    def test_inactive_vacancy_cannot_receive_applications(self):
        self.vacancy.is_active = False
        self.vacancy.save()
        response = self.client.get(reverse('vacancy_apply', args=[self.vacancy.pk]))
        self.assertEqual(response.status_code, 404)