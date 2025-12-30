document.addEventListener('DOMContentLoaded', function() {
    const addGroupBtn = document.getElementById('add-group-btn');
    const groupForm = document.getElementById('group-form');
    const excelTableContainer = document.getElementById('excel-table-container');
    let groups = window.initialGroups || [];

    function renderExcelTable() {
        let rows = [];
        groups.forEach(group => {
            group.forEach(row => rows.push(row));
        });
        if (rows.length === 0) {
            excelTableContainer.innerHTML = '<p>No groups yet.</p>';
            return;
        }
        // Specify the desired column order
        let headers = [
            'Spreadsheet Key',
            'Add Only',
            'Course Section Cluster',
            'ID',
            'Academic Period',
            'Course Sections +'
        ];
        let html = '<table class="excel-table"><thead><tr>';
        headers.forEach(h => html += `<th>${h}</th>`);
        html += '</tr></thead><tbody>';
        rows.forEach((row, rowIdx) => {
            html += '<tr>';
            headers.forEach((h, colIdx) => {
                html += `<td data-row="${rowIdx}" data-col="${h}" tabindex="0">${row[h] !== undefined ? row[h] : ''}</td>`;
            });
            html += '</tr>';
        });
        html += '</tbody></table>';
        excelTableContainer.innerHTML = html;

        // Add inline editing
        document.querySelectorAll('.excel-table td').forEach(cell => {
            cell.addEventListener('click', function() {
                if (cell.querySelector('input')) return;
                const oldValue = cell.textContent;
                const input = document.createElement('input');
                input.type = 'text';
                input.value = oldValue;
                input.style.width = '98%';
                cell.textContent = '';
                cell.appendChild(input);
                input.focus();
                input.setSelectionRange(0, input.value.length);
                input.addEventListener('blur', saveEdit);
                input.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter') {
                        input.blur();
                    } else if (e.key === 'Escape') {
                        cell.textContent = oldValue;
                    }
                });
                function saveEdit() {
                    const newValue = input.value;
                    cell.textContent = newValue;
                    // Update the data in groups
                    const rowIdx = parseInt(cell.getAttribute('data-row'));
                    const col = cell.getAttribute('data-col');
                    let flatRows = [];
                    groups.forEach(group => group.forEach(row => flatRows.push(row)));
                    if (flatRows[rowIdx]) {
                        flatRows[rowIdx][col] = newValue;
                    }
                }
            });
        });
    }

    addGroupBtn.onclick = () => {
        groupForm.style.display = 'block';
        addGroupBtn.style.display = 'none';
    };

    groupForm.onsubmit = async (e) => {
        e.preventDefault();
        const academic_period = document.getElementById('academic-period').value;
        const section_names = document.getElementById('section-names').value;
        const res = await fetch('/cluster_sections', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ academic_period, section_names })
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
