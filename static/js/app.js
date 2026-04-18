let currentAuditId = null;

document.getElementById('auditForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const githubInput = document.getElementById('githubInput').value;
    const liveUrlInput = document.getElementById('liveUrlInput').value;

    const loading = document.getElementById('loading');
    const resultsSection = document.getElementById('resultsSection');
    const errorMsg = document.getElementById('errorMsg');

    loading.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorMsg.classList.add('hidden');

    try {
        const response = await fetch('/audit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                github_identifier: githubInput,
                live_url: liveUrlInput
            })
        });

        const data = await response.json();

        if (response.ok && !data.error) {
            currentAuditId = data.audit_id; // in a real app, store to DB. Here we just use the data returned
            populateDashboard(data);
            resultsSection.classList.remove('hidden');
        } else {
            errorMsg.textContent = data.error || 'An error occurred during the audit.';
            errorMsg.classList.remove('hidden');
        }
    } catch (err) {
        errorMsg.textContent = 'Failed to connect to the server.';
        errorMsg.classList.remove('hidden');
    } finally {
        loading.classList.add('hidden');
    }
});

function populateDashboard(data) {
    // Summary Cards
    const market = data.market_report || {};
    document.getElementById('demoLevel').textContent = market.demonstrated_level || '--';
    document.getElementById('overallScore').textContent = (market.overall_score || '--') + '/10';
    document.getElementById('marketFit').textContent = market.market_fit || '--';

    // Code Analysis
    const github = data.github_data || {};
    document.getElementById('pubRepos').textContent = github.public_repos || '0';
    document.getElementById('totStars').textContent = github.total_stars || '0';
    document.getElementById('topLangs').textContent = Object.keys(github.languages || {}).join(', ') || 'None';

    document.getElementById('modScore').textContent = market.modularity_score || '--';
    document.getElementById('testScore').textContent = market.test_coverage_score || '--';

    // Live Audit
    const audit = data.audit_data;
    const auditContent = document.getElementById('auditContent');
    if (audit && !audit.error) {
        auditContent.innerHTML = `
            <p><strong>URL Audited:</strong> ${audit.url}</p>
            <p><strong>Load Time:</strong> ${audit.load_time_seconds}s</p>
            <p><strong>Page Title:</strong> ${audit.title}</p>
            <h3>Accessibility Quick Check</h3>
            <ul>
                <li>Total Images: ${audit.accessibility?.total_images || 0}</li>
                <li>Images with Alt Text: ${audit.accessibility?.images_with_alt || 0}</li>
                <li>Buttons: ${audit.accessibility?.buttons || 0}</li>
                <li>Links: ${audit.accessibility?.links || 0}</li>
            </ul>
        `;
    } else if (audit && audit.error) {
        auditContent.innerHTML = `<p class="error">${audit.error}</p>`;
    } else {
        auditContent.innerHTML = `<p>No live URL provided for audit.</p>`;
    }

    // Feedback
    const feedbackList = document.getElementById('feedbackList');
    feedbackList.innerHTML = '';
    (market.actionable_feedback || []).forEach(f => {
        const li = document.createElement('li');
        li.textContent = f;
        feedbackList.appendChild(li);
    });

    // Roadmap
    const roadmapList = document.getElementById('roadmapList');
    roadmapList.innerHTML = '';
    (market.roadmap || []).forEach(r => {
        const li = document.createElement('li');
        li.innerHTML = `<strong>Week ${r.week}:</strong> ${r.goal}`;
        roadmapList.appendChild(li);
    });

    // Clear Resume list if exists
    document.getElementById('resumeList').innerHTML = '';
}

document.getElementById('rewriteResumeBtn').addEventListener('click', async () => {
    const githubInput = document.getElementById('githubInput').value;

    try {
        const response = await fetch('/rewrite-resume', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                github_identifier: githubInput
            })
        });

        const data = await response.json();
        const resumeList = document.getElementById('resumeList');
        resumeList.innerHTML = '';

        if (response.ok && data.resume_points) {
            data.resume_points.forEach(p => {
                const li = document.createElement('li');
                li.textContent = p;
                resumeList.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.textContent = data.error || 'Failed to generate resume points.';
            li.className = 'error';
            resumeList.appendChild(li);
        }
    } catch (err) {
        alert('Error communicating with server.');
    }
});

function openTab(evt, tabName) {
    let i, tabcontent, tablinks;
    tabcontent = document.getElementsByClassName("tabcontent");
    for (i = 0; i < tabcontent.length; i++) {
        tabcontent[i].style.display = "none";
    }
    tablinks = document.getElementsByClassName("tablink");
    for (i = 0; i < tablinks.length; i++) {
        tablinks[i].className = tablinks[i].className.replace(" active", "");
    }
    document.getElementById(tabName).style.display = "block";
    evt.currentTarget.className += " active";
}