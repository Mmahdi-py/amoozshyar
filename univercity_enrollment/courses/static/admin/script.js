document.addEventListener('DOMContentLoaded', function () {
            const messages = document.querySelectorAll('.message');
            if (messages.length) {
                setTimeout(() => {
                    messages.forEach(message => message.remove());
                }, 5000); // حذف پیام‌ها بعد از 5 ثانیه
            }
        });

document.addEventListener("DOMContentLoaded", function () {
            const loader = document.getElementById("loader");
            const container = document.querySelector(".container");

            setTimeout(() => {
                loader.style.display = "none"; // مخفی کردن صفحه لودینگ
                container.classList.remove("hidden"); // نمایش محتویات اصلی
            }, 1500); // زمان 1.5 ثانیه برای نمایش لودینگ
        });