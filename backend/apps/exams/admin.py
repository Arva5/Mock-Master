from django.contrib import admin
from .models import Exam, Subject, Topic


class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 1
    fields = ('name', 'code', 'order', 'is_active')
    show_change_link = True


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 1
    fields = ('name', 'order', 'is_active')
    show_change_link = True


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'get_subjects_count', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('code', 'name', 'description')
    ordering = ('code',)
    inlines = [SubjectInline]

    @admin.display(description='Subjects')
    def get_subjects_count(self, obj):
        return obj.subjects.count()


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'exam', 'get_topics_count', 'get_questions_count', 'order', 'is_active')
    list_filter = ('exam', 'is_active')
    search_fields = ('name', 'code', 'exam__name', 'exam__code')
    autocomplete_fields = ('exam',)
    ordering = ('exam', 'order', 'name')
    inlines = [TopicInline]

    @admin.display(description='Topics')
    def get_topics_count(self, obj):
        return obj.topics.count()

    @admin.display(description='Questions')
    def get_questions_count(self, obj):
        return obj.questions.count()


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'get_exam_code', 'get_questions_count', 'order', 'is_active')
    list_filter = ('subject__exam', 'subject', 'is_active')
    search_fields = ('name', 'subject__name', 'subject__exam__code', 'subject__exam__name')
    autocomplete_fields = ('subject',)
    ordering = ('subject', 'order', 'name')

    @admin.display(description='Exam')
    def get_exam_code(self, obj):
        return obj.subject.exam.code if obj.subject and obj.subject.exam else '-'

    @admin.display(description='Questions')
    def get_questions_count(self, obj):
        return obj.questions.count()
