const BASE_URL = window.location.origin; 

function showHome() {
  document.getElementById("content").innerHTML = '<h2>Добро пожаловать 👋</h2><p>Выберите раздел в меню</p>';
}

function loadTasks() {
  loadAndRender('/api/tasks', 'Все Задачи');
}

function loadSolved() {
  loadAndRender('/api/solved', 'Выполненные Задачи');
}

function loadAndRender(endpoint, title) {
    const content = document.getElementById("content");
    content.innerHTML = '<h2>' + title + '</h2><p>Загрузка данных...</p>';

    fetch(BASE_URL + endpoint)
        .then(function(res) {
            if (!res.ok) {
               
                throw new Error('Ошибка HTTP: ' + res.status);
            }
            return res.json();
        })
        .then(function(tasks) {
         
            renderTasks(tasks, title);
        })
        .catch(function(error) {
            content.innerHTML = '<h2 style="color: red;">Ошибка</h2><p>Не удалось получить данные с API: ' + error.message + '</p>';
            console.error("Ошибка при выполнении запроса:", error);
        });
}



function renderTasks(tasks, title) {
  const content = document.getElementById("content");
  
  if (tasks.length === 0) {
    content.innerHTML = '<h2>' + title + '</h2><p>Список задач пуст.</p>';
    return;
  }

  let htmlContent = '<h2>' + title + ' (' + tasks.length + ' шт.)</h2>';
  htmlContent += '<table class="tasks-table">';
  htmlContent += '<thead><tr><th>#</th><th>Название Задачи</th><th>Статус</th></tr></thead>';
  htmlContent += '<tbody>';

  tasks.forEach(function(t, index) {
    let decodedTitle;
    try {
        decodedTitle = JSON.parse('{"text": "' + t.title + '"}').text;
    } catch (e) {
        decodedTitle = t.title; 
    }
    
    const statusText = t.solved ? '✅ Решена' : '❌ Не решена';
    const rowClass = t.solved ? 'solved-row' : ''; 
    
    htmlContent += '<tr class="' + rowClass + '">' +
                   '<td>' + (index + 1) + '</td>' +
                   '<td>' + decodedTitle + '</td>' +
                   '<td>' + statusText + '</td>' +
                   '</tr>';
  });

  htmlContent += '</tbody></table>';
  
  content.innerHTML = htmlContent;
}

document.addEventListener('DOMContentLoaded', showHome);