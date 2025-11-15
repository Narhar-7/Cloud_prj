// Fetch menu dynamically and create input fields
fetch('/menu')
.then(response => response.json())
.then(data => {
    const tbody = document.getElementById('menuTable');
    data.forEach(item => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${item.name}</td>
            <td>₹${item.price}</td>
            <td><input type="number" min="0" value="0" data-id="${item.item_id}"></td>
        `;
        tbody.appendChild(tr);
    });
});

// Handle order submission
document.getElementById("orderForm").onsubmit = async (e) => {
    e.preventDefault();
    const table_number = document.getElementById("table").value;

    // Collect items with quantity > 0
    const items = Array.from(document.querySelectorAll('input[type="number"][data-id]'))
        .map(input => ({
            item_id: parseInt(input.dataset.id),
            quantity: parseInt(input.value)
        }))
        .filter(item => item.quantity > 0);

    if (items.length === 0) {
        alert("Please select at least one item.");
        return;
    }

    const response = await fetch("/order", {
        method: "POST",
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ table_number, items })
    });

    const data = await response.json();
    document.getElementById("message").innerText = `Order ID: ${data.order_id}, Total: ₹${data.total_price}`;
    
    // Reset quantities
    document.querySelectorAll('input[type="number"][data-id]').forEach(input => input.value = 0);
};
