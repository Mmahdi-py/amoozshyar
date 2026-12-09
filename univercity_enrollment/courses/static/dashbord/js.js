/* ============================================================
   اسکریپت مشترک داشبورد — سامانه انتخاب واحد
   ============================================================ */

document.addEventListener('DOMContentLoaded', function () {



    /* ---------- ۲. بستن خودکار پیام‌ها بعد از ۶ ثانیه ---------- */
    // (CSS خودش با animation hideOut بعد از 6s محو می‌کنه،
    //  ولی این برای پاک‌سازی DOM هم مفیده)
    var messages = document.querySelectorAll('.message');
    messages.forEach(function (msg) {
        setTimeout(function () {
            if (msg.parentNode) msg.remove();
        }, 6500);
    });


    /* ---------- ۳. بستن مودال با کلیک روی backdrop یا دکمه close ---------- */
    var modals = document.querySelectorAll('.modal');
    modals.forEach(function (modal) {
        // کلیک روی خود backdrop
        modal.addEventListener('click', function (e) {
            if (e.target === modal) {
                modal.classList.remove('active');
            }
        });

        // دکمه close داخل مودال
        var closeBtn = modal.querySelector('.close-btn');
        if (closeBtn) {
            closeBtn.addEventListener('click', function () {
                modal.classList.remove('active');
            });
        }
    });


    /* ---------- ۴. بستن مودال با کلید Escape ---------- */
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal.active').forEach(function (m) {
                m.classList.remove('active');
            });
        }
    });


    /* ---------- ۵. تأیید قبل از حذف (دکمه‌های danger) ---------- */
    document.querySelectorAll('[data-confirm]').forEach(function (el) {
        el.addEventListener('click', function (e) {
            var msg = el.getAttribute('data-confirm') || 'مطمئنی؟';
            if (!confirm(msg)) {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }
        });
    });


    /* ---------- ۶. فوکوس خودکار روی اولین فیلد فرم ---------- */
    var firstInput = document.querySelector(
        '.container input:not([type="hidden"]):not([disabled]), ' +
        '.card input:not([type="hidden"]):not([disabled])'
    );
    if (firstInput && !firstInput.value) {
        // فقط اگه فیلد خالی بود فوکوس کن (برای صفحه‌های جستجو)
        firstInput.focus();
    }

});