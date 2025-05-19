// اسکریپت برای مدیریت لودر و انیمیشن‌ها
document.addEventListener('DOMContentLoaded', function() {
    // شبیه سازی لودینگ
    setTimeout(function() {
        document.getElementById('loader').style.opacity = '0';
        document.querySelector('.main-container').classList.remove('hidden');

        setTimeout(function() {
            document.getElementById('loader').style.display = 'none';
        }, 500);
    }, 1500);

    // اعتبارسنجی فرم
    const form = document.querySelector('form');
    if (form) {
        form.addEventListener('submit', function(e) {
            let isValid = true;

            // بررسی پر بودن فیلدهای اجباری
            const requiredFields = form.querySelectorAll('[required]');
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.style.borderColor = '#e74c3c';
                    isValid = false;
                } else {
                    field.style.borderColor = '#ddd';
                }
            });

            // اعتبارسنجی کد ملی (حداقل 10 رقم)
            const nationalId = document.getElementById('national_id');
            if (nationalId && nationalId.value.trim().length < 10) {
                nationalId.style.borderColor = '#e74c3c';
                isValid = false;
            }

            // اعتبارسنجی شماره تماس (حداقل 11 رقم)
            const phoneNumber = document.getElementById('phone_number');
            if (phoneNumber && phoneNumber.value.trim().length < 11) {
                phoneNumber.style.borderColor = '#e74c3c';
                isValid = false;
            }

            if (!isValid) {
                e.preventDefault();
                alert('لطفاً تمام فیلدهای ضروری را به درستی پر کنید.');
            }
        });
    }

    // افکت hover روی کارت
    const card = document.querySelector('.card');
    if (card) {
        card.addEventListener('mousemove', function(e) {
            const x = e.clientX - card.getBoundingClientRect().left;
            const y = e.clientY - card.getBoundingClientRect().top;

            const centerX = card.offsetWidth / 2;
            const centerY = card.offsetHeight / 2;

            const angleX = (y - centerY) / 20;
            const angleY = (centerX - x) / 20;

            card.style.transform = `perspective(1000px) rotateX(${angleX}deg) rotateY(${angleY}deg)`;
            card.style.boxShadow = `${-angleY * 2}px ${angleX * 2}px 30px rgba(0, 0, 0, 0.1)`;
        });

        card.addEventListener('mouseleave', function() {
            card.style.transform = 'perspective(1000px) rotateX(0) rotateY(0)';
            card.style.boxShadow = '0 10px 30px rgba(0, 0, 0, 0.1)';
        });
    }
});