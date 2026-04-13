const { execSync } = require('child_process');
const path = require('path');

function getPortPids(port) {
  try {
    const output = execSync(`netstat -ano | findstr :${port} | findstr LISTEN`, { encoding: 'utf-8' });
    const pids = [];
    for (const line of output.trim().split('\n')) {
      const parts = line.trim().split(/\s+/);
      const pid = parts[parts.length - 1];
      if (pid && pid !== '0') {
        pids.push(pid);
      }
    }
    return [...new Set(pids)];
  } catch {
    return [];
  }
}

function killProcess(pid) {
  try {
    execSync(`taskkill /F /PID ${pid}`, { stdio: 'ignore' });
    console.log(`Killed process ${pid}`);
    return true;
  } catch {
    return false;
  }
}

console.log('Checking for processes on ports 8000 and 5173...');

const pids8000 = getPortPids(8000);
const pids5173 = getPortPids(5173);

const allPids = [...new Set([...pids8000, ...pids5173])];

if (allPids.length > 0) {
  console.log(`Found ${allPids.length} process(es) to kill: ${allPids.join(', ')}`);
  for (const pid of allPids) {
    killProcess(pid);
  }
  // Wait a bit for ports to be released
  setTimeout(() => {}, 1000);
} else {
  console.log('No processes found on ports 8000 or 5173');
}
