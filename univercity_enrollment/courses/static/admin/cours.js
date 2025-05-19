// اسکریپت‌های مخصوص صفحه مدیریت دروس
document.addEventListener('DOMContentLoaded', function() {
    // شبیه سازی لودینگ
    setTimeout(function() {
        document.getElementById('loader').style.opacity = '0';
        document.querySelector('.main-container').classList.remove('hidden');

        setTimeout(function() {
            document.getElementById('loader').style.display = 'none';
        }, 500);
    }, 1000);

    // اعتبارسنجی فرم جستجو
    const searchForm = document.querySelector('.search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            const searchInput = document.getElementById('course_code');
            if (!searchInput.value.trim()) {
                e.preventDefault();
                searchInput.style.borderColor = '#e74c3c';
                alert('لطفاً کد یا نام درس را وارد کنید.');
            }
        });
    }

    // افکت hover روی ردیف‌های جدول
    const tableRows = document.querySelectorAll('tbody tr');
    tableRows.forEach(row => {
        row.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(-5px)';
            this.style.boxShadow = '5px 0 15px rgba(0, 0, 0, 0.1)';
            this.style.transition = 'all 0.3s ease';
        });

        row.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
            this.style.boxShadow = 'none';
        });
    });
});