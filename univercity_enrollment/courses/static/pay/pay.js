document.addEventListener('DOMContentLoaded', function() {
    // اعتبارسنجی فرم پرداخت
    const paymentForm = document.querySelector('.payment-form form');
    const amountInput = document.getElementById('amount');

    if (paymentForm && amountInput) {
        // تنظیمات اولیه
        const maxAmount = parseFloat(amountInput.getAttribute('max')) || 0;

        // اعتبارسنجی بلادرنگ
        amountInput.addEventListener('input', function() {
            validateAmountInput(this);
        });

        // اعتبارسنجی نهایی هنگام ارسال فرم
        paymentForm.addEventListener('submit', function(e) {
            if (!validatePaymentForm()) {
                e.preventDefault();
            } else {
                // شبیه‌سازی پردازش پرداخت
                const submitBtn = paymentForm.querySelector('button[type="submit"]');
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> در حال پردازش...';

                // در محیط واقعی اینجا باید با درگاه پرداخت ارتباط برقرار شود
                // setTimeout(() => {
                //     paymentForm.submit();
                // }, 2000);
            }
        });
    }

    // نمایش جزئیات پرداخت در تاریخچه
    const paymentRows = document.querySelectorAll('.payment-history tbody tr');
    paymentRows.forEach(row => {
        row.addEventListener('click', function() {
            showPaymentDetails(this);
        });
    });

    // -------------------- توابع کمکی --------------------

    function validateAmountInput(input) {
        const value = input.value.trim();
        const errorElement = document.getElementById('amount-error') || createErrorElement(input);

        // پاک کردن خطاهای قبلی
        errorElement.textContent = '';
        input.classList.remove('error');

        if (value === '') return;

        const amount = parseFloat(value.replace(/,/g, ''));

        if (isNaN(amount)) {
            showError(input, 'لطفاً فقط عدد وارد کنید');
            return false;
        }

        if (amount <= 0) {
            showError(input, 'مبلغ باید بزرگتر از صفر باشد');
            return false;
        }

        if (amount > maxAmount) {
            showError(input, `مبلغ نمی‌تواند بیشتر از ${maxAmount.toLocaleString('fa-IR')} تومان باشد`);
            return false;
        }

        // قالب‌بندی عدد به صورت اختیاری
        // input.value = amount.toLocaleString('fa-IR');
        return true;
    }

    function validatePaymentForm() {
        const amount = parseFloat(amountInput.value.replace(/,/g, ''));

        if (isNaN(amount)) {
            showError(amountInput, 'لطفاً مبلغ پرداختی را وارد کنید');
            return false;
        }

        if (amount <= 0) {
            showError(amountInput, 'مبلغ پرداختی باید بزرگتر از صفر باشد');
            return false;
        }

        if (amount > maxAmount) {
            showError(amountInput, `مبلغ پرداختی نمی‌تواند بیشتر از بدهی شما (${maxAmount.toLocaleString('fa-IR')} تومان) باشد`);
            return false;
        }

        return true;
    }

    function showError(input, message) {
        input.classList.add('error');
        const errorElement = document.getElementById('amount-error') || createErrorElement(input);
        errorElement.textContent = message;
    }

    function createErrorElement(input) {
        const errorElement = document.createElement('div');
        errorElement.id = 'amount-error';
        errorElement.className = 'error-message';
        input.parentNode.insertBefore(errorElement, input.nextSibling);
        return errorElement;
    }

    function showPaymentDetails(row) {
        const cells = row.cells;
        const details = `
            <div class="payment-details">
                <h3>جزئیات پرداخت</h3>
                <p><strong>تاریخ:</strong> ${cells[0].textContent}</p>
                <p><strong>مبلغ:</strong> ${cells[1].textContent} تومان</p>
                <p><strong>کد پیگیری:</strong> ${cells[2].textContent}</p>
                <p><strong>وضعیت:</strong> ${cells[3].textContent}</p>
            </div>
        `;

        // نمایش در مدال یا alert (بسته به نیاز)
        alert(details.replace(/<[^>]*>/g, '')); // نسخه ساده
        // یا استفاده از یک مدال زیبا
    }
});