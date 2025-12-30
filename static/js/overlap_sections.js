document.addEventListener('DOMContentLoaded', function() {
    const addGroupBtn = document.getElementById('add-group-btn');
    const groupForm = document.getElementById('group-form');
    const excelTableContainer = document.getElementById('excel-table-container');
    let groups = window.initialOverlapGroups || [];

    function renderExcelTable() {
        let rows = [];
        groups.forEach(group => group.forEach(row => rows.push(row)));
        if (rows.length === 0) {
            excelTableContainer.innerHTML = '<p>No groups yet.</p>';
            return;
        }
        let headers = [
            'Spreadsheet Key',
            'Course Section*',
            'Course Section Colocation+',
            'Share Roster',
            'Share Grade Roster',
            'Share Participation',
            'Share Capacity'
        ];
        let html = '<table class="excel-table"><thead><tr>';
        headers.forEach(h => html += `<th>${h}</th>`);
        html += '</tr></thead><tbody>';
        rows.forEach((row, rowIdx) => {
            html += '<tr>';
            headers.forEach(h => html += `<td>${row[h] !== undefined ? row[h] : ''}</td>`);
            html += '</tr>';
        });
        html += '</tbody></table>';
        excelTableContainer.innerHTML = html;
    }

    addGroupBtn.onclick = () => {
        groupForm.style.display = 'block';
        addGroupBtn.style.display = 'none';
    };

    groupForm.onsubmit = async (e) => {
        e.preventDefault();
        const academic_period = document.getElementById('academic-period').value;
        const share_capacity = document.getElementById('share-capacity').value;
        const section_names = document.getElementById('section-names').value;
        const res = await fetch('/overlap_sections', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ academic_period, share_capacity, section_names })
        });
        const data = await res.json();
        if (data.success) {
            groups = data.groups;
            renderExcelTable();
            groupForm.reset();
            groupForm.style.display = 'none';
            addGroupBtn.style.display = 'inline-block';
        }
    };

    // Initial render
    renderExcelTable();
});
