from django.contrib import admin
from .models import (
    Branch, AcademicYear, Pooling, Faculty, InductionProgram, 
    MessTiming, DailyMessMenu, RoutineSlot, RoutineFile, Feedback, Section, 
    Course, CRProfile, Notes, NoteImage, Module, Subject, PYQ, 
    PYQImage, Assignment, Notice, Community, CommunityGroupType,
    CommunityPost, CommunityPostImage, Holiday, StudentPortfolio,
    StudentCertification, StudentProject, StudentEducation, StudentCustomLink
)


class NoteImageInline(admin.TabularInline):
    model = NoteImage
    extra = 3
    fields = ('image', 'caption', 'order')

@admin.register(Notes)
class NotesAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'branch', 'year', 'section', 'subject', 'get_cr_name', 'uploaded_at', 'file')
    list_filter = ('course', 'branch', 'year', 'section', 'subject')
    search_fields = ('title', 'description', 'cr_name', 'cr__name')
    inlines = [NoteImageInline]


class PYQImageInline(admin.TabularInline):
    model = PYQImage
    extra = 3
    fields = ('image', 'caption', 'order')

@admin.register(PYQ)
class PYQAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'branch', 'year', 'semester', 'subject', 'exam_year', 'cr_name', 'uploaded_at')
    list_filter = ('course', 'branch', 'year', 'semester', 'exam_year', 'subject')
    search_fields = ('title', 'description', 'cr_name')
    inlines = [PYQImageInline]


@admin.register(Pooling)
class PoolingAdmin(admin.ModelAdmin):
    list_display = ['id', 'pool']

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'course')
    list_filter = ('course',)
    search_fields = ('name', 'code')

@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('year', 'get_year_display')

@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('name', 'short_code', 'designation', 'branch', 'is_active')
    list_filter = ('designation', 'branch', 'is_active')
    search_fields = ('name', 'short_code', 'email')

@admin.register(InductionProgram)
class InductionProgramAdmin(admin.ModelAdmin):
    list_display = ('day_number', 'date', 'start_time', 'end_time', 'topic_programme', 'venue', 'material_file')
    list_filter = ('date', 'venue')
    search_fields = ('topic_programme', 'external_guest', 'assigned_persons_text')
    filter_horizontal = ('assigned_faculty', 'branches_applicable')

@admin.register(RoutineSlot)
class RoutineSlotAdmin(admin.ModelAdmin):
    list_display = ('section_name', 'lh_room', 'day', 'slot_number', 'start_time', 'end_time', 'subject_code', 'faculty_code')
    list_filter = ('section_name', 'lh_room', 'day')
    search_fields = ('section_name__name', 'subject_code', 'faculty_code', 'subject_name')

@admin.register(RoutineFile)
class RoutineFileAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'updated_at', 'file')
    list_filter = ('is_active', 'updated_at')
    search_fields = ('title',)


@admin.register(MessTiming)
class MessTimingAdmin(admin.ModelAdmin):
    list_display = ('meal_type', 'start_time', 'end_time', 'get_years')
    list_filter = ('meal_type', 'academic_years')
    filter_horizontal = ('academic_years',)

    def get_years(self, obj):
        return ", ".join([y.get_year_display() for y in obj.academic_years.all()])
    get_years.short_description = 'Academic Years'

@admin.register(DailyMessMenu)
class DailyMessMenuAdmin(admin.ModelAdmin):
    list_display = ('day_of_week', 'breakfast', 'lunch', 'hi_tea', 'dinner')
    list_filter = ('day_of_week',)

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'created_at', 'short_message')
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'message')

    def short_message(self, obj):
        return obj.message[:60] + "..." if len(obj.message) > 60 else obj.message
    short_message.short_description = 'Message Preview'

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')

@admin.register(CRProfile)
class CRProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'year', 'branch', 'section', 'email', 'phone', 'is_active')
    list_filter = ('year', 'branch', 'section', 'is_active')
    search_fields = ('name', 'email', 'phone')

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'branch', 'year', 'semester', 'subject', 'author', 'uploaded_at')
    list_filter = ('course', 'branch', 'year', 'semester', 'subject')
    search_fields = ('title', 'description', 'author')

@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('notice', 'n_url', 'is_active', 'updated_at')
    list_filter = ('is_active', 'updated_at')

# group admin register
@admin.register(CommunityGroupType)
class CommunityGroupTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

# club admin register
@admin.register(Community)
class CommunityAdmin(admin.ModelAdmin):
    list_display = ('get_username', 'group_name', 'group_type')
    list_filter = ('group_type',)
    search_fields = ('user__username', 'group_name')

    @admin.display(description='Username')
    def get_username(self, obj):
        return obj.user.username if obj.user_id else '-'

class CommunityPostImageInline(admin.TabularInline):
    model = CommunityPostImage
    extra = 1

# post admin register
@admin.register(CommunityPost)
class CommunityPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'community', 'post_type', 'status', 'created_at')
    list_filter = ('post_type', 'status', 'community')
    search_fields = ('title', 'description')
    inlines = [CommunityPostImageInline]

# Holiday admin register
@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('title', 'dec', 'holiday_start', 'holiday_end', 'is_class', 'is_mess')
    list_filter = ('holiday_start', 'holiday_end', 'is_class', 'is_mess')
    search_fields = ('title', 'dec')

class StudentCertificationInline(admin.TabularInline):
    model = StudentCertification
    extra = 1

class StudentProjectInline(admin.TabularInline):
    model = StudentProject
    extra = 1

class StudentEducationInline(admin.TabularInline):
    model = StudentEducation
    extra = 1

class StudentCustomLinkInline(admin.TabularInline):
    model = StudentCustomLink
    extra = 1

# StudentPortfolio admin register
@admin.register(StudentPortfolio)
class StudentPortfolioAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'admission_year', 'department', 'is_public', 'is_block', 'is_cr', 'is_bluetick', 'created_at')
    list_filter = ('is_public', 'is_block', 'is_cr', 'is_bluetick', 'batch_year', 'department', 'created_at')
    search_fields = ('user__username', 'user__email', 'full_name', 'headline', 'skills', 'hobbies', 'bio')
    list_editable = ('is_public', 'is_block', 'is_cr', 'is_bluetick')
    inlines = [StudentEducationInline, StudentProjectInline, StudentCertificationInline, StudentCustomLinkInline]

@admin.register(StudentCertification)
class StudentCertificationAdmin(admin.ModelAdmin):
    list_display = ('name', 'issuing_organization', 'profile', 'issue_date', 'expiration_date')
    search_fields = ('name', 'issuing_organization', 'profile__user__username')
    list_filter = ('issuing_organization', 'issue_date')

@admin.register(StudentProject)
class StudentProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'profile', 'is_current', 'start_date', 'end_date')
    search_fields = ('title', 'description', 'skills_used', 'profile__user__username')
    list_filter = ('is_current', 'start_date')

@admin.register(StudentEducation)
class StudentEducationAdmin(admin.ModelAdmin):
    list_display = ('institution', 'degree', 'field_of_study', 'profile', 'start_year', 'end_year')
    search_fields = ('institution', 'degree', 'field_of_study', 'profile__user__username')
    list_filter = ('start_year', 'end_year')

@admin.register(StudentCustomLink)
class StudentCustomLinkAdmin(admin.ModelAdmin):
    list_display = ('title', 'url', 'profile', 'icon_name', 'order', 'is_active', 'click_count')
    search_fields = ('title', 'url', 'profile__user__username')
    list_filter = ('is_active', 'icon_name')
    list_editable = ('order', 'is_active')
