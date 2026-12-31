import { Worker } from "node:worker_threads";

/** Run a script as its command line does, in a thread of its own and from the folder `cwd`.
 * It changes the folder of the whole process, so never run two at once. */
export async function runCli(script, argv, cwd = process.cwd()) {
  const before = process.cwd();
  process.chdir(cwd);
  try {
    const worker = new Worker(script, { argv, stdout: true, stderr: true });
    const output = { stdout: "", stderr: "" };
    const closed = ["stdout", "stderr"].map(
      (name) =>
        new Promise((done) => {
          const stream = worker[name].setEncoding("utf8");
          stream.on("data", (chunk) => (output[name] += chunk));
          stream.on("end", done);
        })
    );
    const status = await new Promise((done, fail) => worker.on("error", fail).on("exit", done));
    await Promise.all(closed);
    return { status, ...output };
  } finally {
    process.chdir(before);
  }
}
