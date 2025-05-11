        // افزودن انیمیشن هنگام لود صفحه
        document.addEventListener('DOMContentLoaded', function() {
            // انیمیشن برای سرویس‌ها
            const services = document.querySelectorAll('.service');
            services.forEach((service, index) => {
                setTimeout(() => {
                    service.style.opacity = '1';
                    service.style.transform = 'translateY(0)';
                }, index * 100);
            });
        });