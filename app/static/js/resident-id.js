
(() => {

    const birth = document.getElementById('birth_date');

    const keys = [
        'pwd',
        'solo_parent',
        'senior_citizen'
    ];

    const get = id => document.getElementById(id);


    // ==========================================
    // EXTRACT ID NUMBER FROM OCR TEXT
    // ==========================================

    function extractIDNumber(text) {

        const cleanedText = (text || "")
            .toUpperCase()
            .replace(/\r/g, "")
            .replace(/[–—−]/g, "-");

        const patterns = [

            // ID No., ID Number, Identification Number
            /\b(?:ID(?:ENTIFICATION)?|PWD|OSCA|SOLO\s+PARENT)\s*(?:CARD\s*)?(?:NO\.?|NUMBER)\s*[:#.]?\s*([A-Z]{0,10}(?:[-/])?\d+(?:[-/][A-Z0-9]*\d[A-Z0-9]*)*)/i,

            // ID #123456
            /\bID\s*#\s*([A-Z]{0,10}(?:[-/])?\d+(?:[-/][A-Z0-9]*\d[A-Z0-9]*)*)/i,

            // Card No. or Card Number
            /\bCARD\s*(?:NO\.?|NUMBER)\s*[:#.]?\s*([A-Z]{0,10}(?:[-/])?\d+(?:[-/][A-Z0-9]*\d[A-Z0-9]*)*)/i

        ];

        for (const pattern of patterns) {

            const match = cleanedText.match(pattern);

            if (match && match[1]) {

                const idNumber = match[1]
                    .trim()
                    .toUpperCase();

                if (
                    /\d/.test(idNumber) &&
                    idNumber.length <= 80
                ) {
                    return idNumber;
                }

            }

        }

        return "";

    }


    // ==========================================
    // AUTOMATIC AGE AND ID FIELD VALIDATION
    // ==========================================

    function refresh() {

        const parts = birth.value
            .split('-')
            .map(Number);

        const now = new Date();

        const age = parts.length === 3
            ? now.getFullYear() - parts[0] -
                (
                    now.getMonth() + 1 < parts[1] ||
                    (
                        now.getMonth() + 1 === parts[1] &&
                        now.getDate() < parts[2]
                    )
                    ? 1 : 0
                )
            : -1;

        get('flag_senior_citizen').checked = age >= 60;

        for (const key of keys) {

            const active = get('flag_' + key).checked;

            const box = get('fields_' + key);

            const file = get(key + '_id_file');

            const number = get(key + '_id_number');

            box.hidden = !active;

            file.disabled = !active;

            number.disabled = !active;

            file.required =
                active && box.dataset.existing !== 'yes';

            number.required = active;

        }

    }


    // ==========================================
    // BIRTH DATE EVENT
    // ==========================================

    birth.addEventListener('change', refresh);


    // ==========================================
    // ID UPLOAD AND OCR SCANNER
    // ==========================================

    for (const key of keys) {

        get('flag_' + key)
            .addEventListener('change', refresh);

        const file = get(key + '_id_file');

        const number = get(key + '_id_number');

        const status = get('status_' + key);

        const preview = get('preview_' + key);

        let sequence = 0;

        let url;

        const originalNumber = number.value;


        // ======================================
        // FILE UPLOAD EVENT
        // ======================================

        file.addEventListener('change', async () => {

            const run = ++sequence;

            const image = file.files[0];


            // Remove previous image preview

            if (url) {

                URL.revokeObjectURL(url);

                url = null;

            }

            preview.hidden = true;

            preview.removeAttribute('src');

            file.setCustomValidity('');

            status.className = 'field-message';


            // No image selected

            if (!image) {

                number.value = originalNumber;

                status.textContent =
                    'Upload an ID or enter the number manually.';

                return;

            }


            // Clear previous ID number

            number.value = '';


            // ==================================
            // IMAGE VALIDATION
            // ==================================

            const allowedTypes = [
                'image/jpeg',
                'image/png'
            ];

            const maxSize = 5 * 1024 * 1024;

            if (
                !allowedTypes.includes(image.type) ||
                image.size > maxSize
            ) {

                file.setCustomValidity(
                    'Choose a JPG or PNG under 5 MB.'
                );

                status.textContent =
                    'Invalid image. Please upload a valid JPG or PNG.';

                status.className =
                    'field-message error';

                return;

            }


            // ==================================
            // IMAGE PREVIEW
            // ==================================

            url = URL.createObjectURL(image);

            preview.src = url;

            preview.hidden = false;


            // ==================================
            // OCR SCANNING
            // ==================================

            status.textContent = 'Scanning ID...';

            try {

                const result = await Tesseract.recognize(
                    image,
                    'eng',
                    {
                        logger: message => {

                            if (
                                run === sequence &&
                                message.status === 'recognizing text'
                            ) {

                                const progress = Math.round(
                                    message.progress * 100
                                );

                                status.textContent =
                                    `Scanning ID... ${progress}%`;

                            }

                        }
                    }
                );


                // Ignore outdated scan results

                if (run !== sequence) {
                    return;
                }


                // Extract only the ID number

                const idNumber = extractIDNumber(
                    result.data.text
                );


                // ==================================
                // DISPLAY SCAN RESULT
                // ==================================

                if (idNumber && !number.value) {

                    number.value = idNumber;

                    status.textContent =
                        'ID number detected. Please verify against the image.';

                    status.className =
                        'field-message success';

                } else if (number.value) {

                    status.textContent =
                        'Please verify the entered ID number.';

                    status.className =
                        'field-message';

                } else {

                    status.textContent =
                        'ID number not detected. Please enter it manually.';

                    status.className =
                        'field-message error';

                }

            } catch (error) {

                if (run === sequence) {

                    status.textContent =
                        'OCR unavailable. Please enter the ID number manually.';

                    status.className =
                        'field-message error';

                }

            }

        });


        // ======================================
        // MANUAL ID NUMBER INPUT
        // ======================================

        number.addEventListener('blur', () => {

            number.value = number.value
                .trim()
                .toUpperCase();

        });

    }


    // ==========================================
    // INITIALIZE FORM
    // ==========================================

    refresh();

})();
