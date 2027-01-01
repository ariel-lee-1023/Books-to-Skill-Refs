// Optional adapter for a JS host with exec_command, per-session store/load and text.
// Keep the tool result only until a later reader turn supplies its disposition.
// Only this trusted helper is executable. The returned text is always data.
(async ({root, ledger, source, note, seen, take = 4, at, stop = false, retry = false}) => {
    const key = "reading-window:" + ledger
    const prior = load(key)
    if (![root, ledger, source].every(x => typeof x === "string" && x.startsWith("/")))
        throw Error("Supply absolute root, ledger and source paths")
    if ((seen === undefined) !== (note === undefined) ||
        (note !== undefined && (typeof seen !== "string" || !/^[0-9a-f]{6}$/.test(seen))))
        throw Error("Supply the three visible pairs as seen and a reader note, or retry with no receipt.")
    if (note !== undefined && (!prior || retry || typeof note !== "string" || !note.trim()))
        throw Error("A note needs a previously returned window. Reopen it if the session changed.")
    if (prior && note === undefined && !retry)
        throw Error("Review the pending window. Use a note to accept it or retry:true to reopen.")
    const quote = value => "'" + String(value).replaceAll("'", "'\"'\"'") + "'"
    const args = ["python3", "tools/read_window.py", "next", ledger, source, "--take", take]
    if (at !== undefined) args.push("--at", at)
    if (stop) args.push("--stop")
    let input = ""
    if (note !== undefined) {
        args.push("--received", "-", "--seen", seen, "--note", note)
        input = "printf '%s' " + quote(prior) + " | "
    }
    const r = await tools.exec_command({workdir: root, cmd: input + args.map(quote).join(" "),
                                        max_output_tokens: 30000, yield_time_ms: 30000})
    if (r.exit_code !== 0) throw Error("No new receipt confirmed by client. Inspect ledger. " +
                                      (r.output || "").slice(-450))
    store(key, null)
    if (!r.output) {
        text(stop ? "Paused. Check ledger for gaps." : "No pending blocks. Check source and ledger.")
        return
    }
    // Fail before displaying an elision. The Python side also compares every byte
    // on acknowledgement, including replacements of exactly the same length.
    const m = /^BEGIN ([^\n]+) size (\d+)\n/.exec(r.output)
    const end = m && "END " + m[1] + "\n"
    if (!m || !r.output.endsWith(end) ||
        encodeURIComponent(r.output.slice(m[0].length, -end.length)).replace(/%../g, ".").length !== Number(m[2]))
        throw Error("Incomplete return. Reopen the pending window with a smaller take and no note.")
    store(key, r.output)
    text(r.output)
})
