document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('mhForm');
    const resultDiv = document.getElementById('mhResult');
    const resultContent = document.getElementById('mhResultContent');

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        const data = new FormData(form);
        
        // Logical Checks
        const isExhausted = data.get('q4') === 'exhausted';
        const isIsolating = data.get('q6') === 'no';
        const isAnxious = data.get('q5') === 'no' || data.get('q7') === 'high';
        const isLost = data.get('q10') === 'no';
        const inCrisis = data.get('q3') === 'yes';

        let reportTitle = "Your Personalized Resilience Plan";
        let steps = [];

        if (inCrisis) {
            reportTitle = "Priority Support Needed";
            steps.push("<strong>Call your lead oncologist immediately</strong> to discuss these feelings.");
            steps.push("Contact a mental health professional specializing in chronic illness.");
        }

        if (isAnxious) {
            steps.push("<strong>Practice 'Box Breathing':</strong> Inhale 4s, Hold 4s, Exhale 4s, Hold 4s. Repeat 5 times.");
            steps.push("Watch our 'Feeling Anxious' meditation video in the cards above.");
        }

        if (isIsolating) {
            steps.push("<strong>Social Action:</strong> Send one text message to a loved one just saying 'Hi, thinking of you.'");
            steps.push("Join a 15-minute online support group session today.");
        }

        if (isExhausted) {
            steps.push("<strong>Physical Rest:</strong> Prioritize a 20-minute nap or quiet time with no screens.");
        }

        if (isLost) {
            steps.push("<strong>Treatment Clarity:</strong> Write down 3 specific questions for your doctor for your next visit.");
        }

        // Default if they are doing well
        if (steps.length === 0) {
            steps.push("Keep maintaining your current routine!");
            steps.push("Share your positive energy with someone else in a support forum.");
        }

        // Build the HTML
        resultContent.innerHTML = `
            <h3 style="color:#0d9488; margin-bottom:15px;">${reportTitle}</h3>
            <p>Based on your answers, here is exactly what you should focus on next:</p>
            <ul style="text-align:left; line-height:1.8; margin-top:15px;">
                ${steps.map(s => `<li>${s}</li>`).join('')}
            </ul>
        `;

        form.style.display = 'none';
        resultDiv.style.display = 'block';
    });

    document.getElementById('mhBack').onclick = () => {
        resultDiv.style.display = 'none';
        form.style.display = 'block';
        form.reset();
    };
});