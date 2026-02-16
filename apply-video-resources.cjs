const fs = require('fs');
const path = require('path');

const lessonsDir = path.join(__dirname, 'content', 'lessons');
const verified = JSON.parse(fs.readFileSync(path.join(__dirname, 'video-resources-verified.json'), 'utf-8'));

let updated = 0;
const errors = [];

for (const [lessonId, resources] of Object.entries(verified.lessons)) {
  const filePath = path.join(lessonsDir, lessonId + '.json');

  if (!fs.existsSync(filePath)) {
    errors.push(lessonId + ': file not found');
    continue;
  }

  try {
    const lesson = JSON.parse(fs.readFileSync(filePath, 'utf-8'));
    const oldCount = (lesson.videoResources || []).length;
    lesson.videoResources = resources;
    fs.writeFileSync(filePath, JSON.stringify(lesson, null, 2) + '\n');
    console.log(lessonId + ': replaced ' + oldCount + ' -> ' + resources.length + ' video resources');
    updated++;
  } catch (err) {
    errors.push(lessonId + ': ' + err.message);
  }
}

console.log('\nUpdated: ' + updated + '/15 lessons');
if (errors.length > 0) console.log('Errors: ' + errors.join(', '));
