// Async body for cy_tools_execute({code: ..., input: {query: "example"}}).
const summary = await tools.call('system.summary', {});
const processes = await tools.call('process.list', {query: input.query, limit: 5});
const selected = [];
for (const process of processes.items) {
  const detail = await tools.call('process.get', {pid: process.pid, created: process.created});
  selected.push({pid: detail.process.pid, name: detail.process.name, cpu: detail.process.cpu_percent});
}
return {cpu: summary.cpu_percent, selected};
