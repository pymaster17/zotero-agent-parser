/* global Zotero, Components */

var AgentParserOutput = {
	LEGACY_MARKDOWN_FILE: 'full.md',
	METADATA_FILE: 'meta.json',
	IMAGES_DIR: 'images',
	// Characters of repeated text that count as degenerate output
	MIN_REPETITION: 400,


	getMarkdownFileName(filePath) {
		let stem = PathUtils.filename(filePath).replace(/\.pdf$/i, '');
		return stem ? `${stem}.md` : this.LEGACY_MARKDOWN_FILE;
	},


	_isSafeMarkdownName(name) {
		return typeof name == 'string' && /\.md$/i.test(name) && !/[/\\]/.test(name) && name != '.' && name != '..';
	},


	/**
	 * Directory for parse results
	 *
	 * For stored files, results live directly in the attachment's storage directory alongside the
	 * PDF, so that WebDAV file sync (which uploads the whole directory as a ZIP) includes them.
	 * For linked files, they go in a sibling directory named after the PDF to avoid collisions
	 * when multiple linked PDFs share a folder.
	 */
	getOutputDir(item, filePath, legacyDirName) {
		if (this.isStoredFile(item)) {
			return Zotero.Attachments.getStorageDirectory(item).path;
		}
		let dirName = Zotero.File.getValidFileName(legacyDirName || 'parsed');
		let stem = PathUtils.filename(filePath).replace(/\.pdf$/i, '');
		return PathUtils.join(PathUtils.parent(filePath), `${stem}.${dirName}`);
	},


	getLegacyOutputDir(item, filePath, legacyDirName) {
		if (!this.isStoredFile(item)) {
			return null;
		}
		let dirName = Zotero.File.getValidFileName(legacyDirName || 'parsed');
		return PathUtils.join(Zotero.Attachments.getStorageDirectory(item).path, dirName);
	},


	isStoredFile(item) {
		return item.isImportedAttachment();
	},


	async _readMetadata(metaPath) {
		try {
			let raw = await IOUtils.readUTF8(metaPath);
			let meta = JSON.parse(raw);
			return meta && typeof meta == 'object' ? meta : null;
		}
		catch (e) {
			return null;
		}
	},


	/**
	 * Locate the parsed Markdown file for an attachment (current flat/named file, renamed file
	 * recorded in meta.json, or legacy full.md)
	 */
	async getMarkdownPath(item, filePath, legacyDirName) {
		let outputDir = this.getOutputDir(item, filePath, legacyDirName);
		let mdPath = PathUtils.join(outputDir, this.getMarkdownFileName(filePath));
		if (await IOUtils.exists(mdPath)) {
			return mdPath;
		}
		let meta = await this._readMetadata(PathUtils.join(outputDir, this.METADATA_FILE));
		if (this._isSafeMarkdownName(meta?.output_file)) {
			let trackedPath = PathUtils.join(outputDir, meta.output_file);
			if (await IOUtils.exists(trackedPath)) {
				return trackedPath;
			}
		}
		if (!this.isStoredFile(item)) {
			let legacyPath = PathUtils.join(outputDir, this.LEGACY_MARKDOWN_FILE);
			return (await IOUtils.exists(legacyPath)) ? legacyPath : null;
		}
		let legacyDir = this.getLegacyOutputDir(item, filePath, legacyDirName);
		if (legacyDir) {
			let legacyPath = PathUtils.join(legacyDir, this.LEGACY_MARKDOWN_FILE);
			if (await IOUtils.exists(legacyPath)) {
				return legacyPath;
			}
		}
		return null;
	},


	async _readHashFromMeta(metaPath) {
		let meta = await this._readMetadata(metaPath);
		if (meta && typeof meta.source_sha256 == 'string' && /^[0-9a-f]{64}$/.test(meta.source_sha256)) {
			return meta.source_sha256;
		}
		return null;
	},


	async _readHashFromLegacyMarkdown(mdPath) {
		try {
			let md = await IOUtils.readUTF8(mdPath);
			let frontMatter = md.match(/^---\n([\s\S]*?)\n---\n/);
			let match = frontMatter && frontMatter[1].match(/^source_sha256: "([0-9a-f]{64})"$/m);
			return match ? match[1] : null;
		}
		catch (e) {
			return null;
		}
	},


	/**
	 * Get the SHA-256 of the PDF that existing results were generated from, checking current
	 * meta.json, legacy meta.json, and legacy YAML front matter in full.md
	 */
	async readSourceHash(outputDir, { legacyDir = null } = {}) {
		let hash = await this._readHashFromMeta(PathUtils.join(outputDir, this.METADATA_FILE));
		if (hash) {
			return hash;
		}
		if (legacyDir) {
			hash = await this._readHashFromMeta(PathUtils.join(legacyDir, this.METADATA_FILE));
			if (hash) {
				return hash;
			}
			hash = await this._readHashFromLegacyMarkdown(PathUtils.join(legacyDir, this.LEGACY_MARKDOWN_FILE));
			if (hash) {
				return hash;
			}
		}
		return this._readHashFromLegacyMarkdown(PathUtils.join(outputDir, this.LEGACY_MARKDOWN_FILE));
	},
	
	
	async sha256(path) {
		let { classes: Cc, interfaces: Ci } = Components;
		let hash = Cc["@mozilla.org/security/hash;1"].createInstance(Ci.nsICryptoHash);
		hash.init(Ci.nsICryptoHash.SHA256);
		let stream = Cc["@mozilla.org/network/file-input-stream;1"]
			.createInstance(Ci.nsIFileInputStream);
		stream.init(Zotero.File.pathToFile(path), -1, -1, 0);
		try {
			// PR_UINT32_MAX reads the whole stream
			hash.updateFromStream(stream, 0xffffffff);
		}
		finally {
			stream.close();
		}
		let bin = hash.finish(false);
		return Array.from(bin, c => c.charCodeAt(0).toString(16).padStart(2, '0')).join('');
	},


	/**
	 * Extract a ZIP file into a directory, rejecting entries that would escape it
	 */
	async extractZip(zipPath, destDir) {
		let { classes: Cc, interfaces: Ci, utils: Cu } = Components;
		let zipReader = Cc["@mozilla.org/libjar/zip-reader;1"].createInstance(Ci.nsIZipReader);
		zipReader.open(Zotero.File.pathToFile(zipPath));
		try {
			zipReader.test(null);
			let entries = zipReader.findEntries(null);
			while (entries.hasMore()) {
				let entryName = entries.getNext();
				let entry = zipReader.getEntry(entryName);
				if (entry.isDirectory) {
					continue;
				}
				let parts = entryName.split(/[/\\]/).filter(x => x && x != '.');
				if (!parts.length
						|| parts.some(x => x == '..')
						|| /^([a-zA-Z]:|[/\\])/.test(entryName)
						|| parts[0] == '__MACOSX') {
					Zotero.debug(`Agent Parser: Skipping ZIP entry ${entryName}`);
					continue;
				}
				parts = parts.map(x => Zotero.File.getValidFileName(x));
				let destPath = PathUtils.join(destDir, ...parts);
				await IOUtils.makeDirectory(PathUtils.parent(destPath), { ignoreExisting: true });
				zipReader.extract(entryName, Zotero.File.pathToFile(destPath));
			}
		}
		finally {
			zipReader.close();
			// Release file handles on Windows
			Cu.forceGC();
		}
		await IOUtils.remove(zipPath, { ignoreAbsent: true });
	},


	/**
	 * Reduce raw backend output to what agents need:
	 *
	 *   <title>.md  Markdown with a top HTML comment instructing AI Agents
	 *   meta.json   Plugin/parsing metadata (source PDF hash, parser info)
	 *   images/     Images referenced from the Markdown
	 *
	 * Everything else the parser returns (JSON intermediates, a copy of the PDF, crops of equations
	 * and tables that the Markdown contains as LaTeX/HTML, etc.) is removed.
	 */
	/**
	 * @param {Object} options.parser - What the provider returned, with at least `service`
	 * @param {Object} [options.parserFields] - Provider-specific metadata, written as
	 *     parser_<name> in meta.json
	 */
	async finalize(stagingDir, { attachment, filePath, sha256, parser, parserFields = {} }) {
		await this._hoistSingleDirectory(stagingDir);
		
		let files = await this._listFiles(stagingDir);
		
		let mdFiles = files.filter(x => /\.md$/i.test(x));
		let mainMD = ['full.md', 'markdown.md'].find(x => mdFiles.includes(x))
			|| mdFiles.find(x => !x.includes('/'))
			|| mdFiles[0];
		if (!mainMD) {
			throw new Error("Parser output does not contain a Markdown file: " + files.join(', '));
		}
		let md = await IOUtils.readUTF8(PathUtils.join(stagingDir, ...mainMD.split('/')));
		
		for (let path of await IOUtils.getChildren(stagingDir)) {
			if (PathUtils.filename(path) != this.IMAGES_DIR) {
				await IOUtils.remove(path, { recursive: true });
			}
		}
		await this._pruneImages(PathUtils.join(stagingDir, this.IMAGES_DIR), md);

		let repetition = this.findRepetition(md);
		let fileName = PathUtils.filename(filePath);
		let markdownFile = this.getMarkdownFileName(filePath);
		let sourceRelPath = this.isStoredFile(attachment) ? `./${fileName}` : `../${fileName}`;
		let meta = {
			parsedAt: new Date().toISOString(),
			parser,
			parserFields,
			outputFile: markdownFile,
			source: {
				attachmentKey: attachment.key,
				fileName,
				sha256
			}
		};
		await IOUtils.writeUTF8(
			PathUtils.join(stagingDir, markdownFile),
			this.buildAgentPrompt(sourceRelPath) + md
		);
		await IOUtils.writeUTF8(
			PathUtils.join(stagingDir, this.METADATA_FILE),
			JSON.stringify(this.buildMetadata(meta), null, 2) + '\n'
		);
		return { repetition, markdownFile };
	},


	buildAgentPrompt(sourceRelPath) {
		let safePath = String(sourceRelPath).replace(/-->/g, '-- >');
		return [
			'<!--',
			'Note for AI Agents:',
			`- Source: This Markdown file was automatically parsed from the original paper PDF located at \`${safePath}\` (relative to this file).`,
			'- Image links: Extracted figures are stored in `./images/` and referenced using relative paths — `![](images/<filename>)` in Markdown or `<img src="images/<filename>">` inside HTML tables. Resolve image paths relative to this Markdown file\'s directory.',
			`- Fallback to original PDF: Automated PDF parsing may occasionally distort complex equations, tables, multi-column layouts, or figures. If any part looks garbled, truncated, or questionable, inspect the referenced image in \`./images/\` or read the original PDF directly at \`${safePath}\`.`,
			'-->',
			'',
			''
		].join('\n');
	},
	
	
	/**
	 * Find degenerate output, where a model got stuck emitting the same text over and over
	 *
	 * Looks for a unit of 8-400 characters repeated at least 5 times and covering at least
	 * MIN_REPETITION characters. Only units with real content (letters or CJK, outside of HTML
	 * tags) count, so that repeated punctuation, numbers, or empty table cells don't.
	 *
	 * A repeated unit of length p means text[i] == text[i + p] for a stretch of at least
	 * max(4p, MIN_REPETITION - p) characters, which is never shorter than 4/5 of MIN_REPETITION.
	 * So for each p, it's enough to compare at positions that far apart and expand around matches.
	 *
	 * @return {Object|null} - { unit, length } of the longest run, or null if there's none
	 */
	findRepetition(text) {
		const MIN_UNIT = 8;
		const MAX_UNIT = 400;
		const MIN_REPEATS = 5;
		let stride = Math.floor(this.MIN_REPETITION * (MIN_REPEATS - 1) / MIN_REPEATS) - 1;
		let same = (i, p) => text.charCodeAt(i) == text.charCodeAt(i + p);
		let longest = null;
		for (let p = MIN_UNIT; p <= MAX_UNIT; p++) {
			for (let i = 0; i + p < text.length; i += stride) {
				if (!same(i, p)) {
					continue;
				}
				let start = i;
				let end = i;
				while (start > 0 && same(start - 1, p)) {
					start--;
				}
				while (end + 1 + p < text.length && same(end + 1, p)) {
					end++;
				}
				let streak = end - start + 1;
				let length = streak + p;
				if (streak >= (MIN_REPEATS - 1) * p
						&& length >= this.MIN_REPETITION
						&& !(longest && longest.length >= length)) {
					let unit = text.substr(start, p);
					if (/[A-Za-z\u4e00-\u9fff]/.test(unit.replace(/<[^>]*>/g, ''))) {
						longest = { unit, length };
					}
				}
				// Skip the samples inside this stretch
				i = end - end % stride;
			}
		}
		return longest;
	},
	
	
	/**
	 * Install parsed outputs from stagingDir into outputDir.
	 *
	 * For stored files, outputDir is the attachment's storage directory containing the source PDF,
	 * so only the parsed files (Markdown, images/, meta.json) and any superseded legacy outputDir
	 * are replaced -- never remove outputDir itself.
	 */
	async install(stagingDir, outputDir, { isStoredFile = true, markdownFile, legacyDir = null } = {}) {
		if (!isStoredFile) {
			await IOUtils.remove(outputDir, { recursive: true, ignoreAbsent: true });
			await IOUtils.makeDirectory(PathUtils.parent(outputDir), { ignoreExisting: true });
			await IOUtils.move(stagingDir, outputDir);
			return;
		}
		await IOUtils.makeDirectory(outputDir, { ignoreExisting: true });
		let prevMeta = await this._readMetadata(PathUtils.join(outputDir, this.METADATA_FILE));
		if (this._isSafeMarkdownName(prevMeta?.output_file) && prevMeta.output_file != markdownFile) {
			await IOUtils.remove(PathUtils.join(outputDir, prevMeta.output_file), { ignoreAbsent: true });
		}
		let destImages = PathUtils.join(outputDir, this.IMAGES_DIR);
		await IOUtils.remove(destImages, { recursive: true, ignoreAbsent: true });
		let srcImages = PathUtils.join(stagingDir, this.IMAGES_DIR);
		if (await IOUtils.exists(srcImages)) {
			await IOUtils.move(srcImages, destImages);
		}
		let destMD = PathUtils.join(outputDir, markdownFile);
		await IOUtils.remove(destMD, { ignoreAbsent: true });
		await IOUtils.move(PathUtils.join(stagingDir, markdownFile), destMD);
		let destMeta = PathUtils.join(outputDir, this.METADATA_FILE);
		await IOUtils.remove(destMeta, { ignoreAbsent: true });
		await IOUtils.move(PathUtils.join(stagingDir, this.METADATA_FILE), destMeta);
		if (legacyDir && legacyDir != outputDir
				&& (await IOUtils.exists(PathUtils.join(legacyDir, this.LEGACY_MARKDOWN_FILE)))) {
			await IOUtils.remove(legacyDir, { recursive: true, ignoreAbsent: true });
		}
	},


	buildMetadata({ parsedAt, parser, parserFields, outputFile, source }) {
		let data = {};
		let add = (key, value) => {
			if (value === null || value === undefined || value === '' || (Array.isArray(value) && !value.length)) {
				return;
			}
			data[key] = value;
		};
		add('zotero_attachment_key', source.attachmentKey);
		add('source_file', source.fileName);
		add('source_sha256', source.sha256);
		add('output_file', outputFile);
		add('parser', parser.service);
		for (let [name, value] of Object.entries(parserFields || {})) {
			add('parser_' + name, value);
		}
		add('parser_fallback_reason', parser.fallbackReason);
		add('parsed_at', parsedAt);
		return data;
	},


	/**
	 * Make sure the new files reach other computers via WebDAV
	 *
	 * File sync only looks at the main file, so we mark the attachment for upload and bump the
	 * PDF's modification time. The new mtime ends up in the .prop file on the server, which makes
	 * other computers download the ZIP (including the parse results) even if they already have
	 * the PDF.
	 *
	 * Zotero Storage uploads PDFs as single files rather than as a ZIP of the directory, so this
	 * only helps for WebDAV.
	 */
	async markForSync(attachment, filePath) {
		if (!this.isStoredFile(attachment)) {
			return false;
		}
		let mode;
		try {
			mode = Zotero.Sync.Storage.Local.getModeForLibrary(attachment.libraryID);
		}
		catch (e) {
			return false;
		}
		if (mode != 'webdav' || !Zotero.Sync.Storage.Local.getEnabledForLibrary(attachment.libraryID)) {
			return false;
		}
		await IOUtils.setModificationTime(filePath, Date.now());
		await Zotero.Sync.Storage.Local.updateSyncStates(
			[attachment],
			Zotero.Sync.Storage.Local.SYNC_STATE_TO_UPLOAD
		);
		return true;
	},


	async _listFiles(dir, prefix = '') {
		let files = [];
		for (let path of await IOUtils.getChildren(dir)) {
			let name = PathUtils.filename(path);
			let rel = prefix ? `${prefix}/${name}` : name;
			let info = await IOUtils.stat(path);
			if (info.type == 'directory') {
				files.push(...await this._listFiles(path, rel));
			}
			else {
				files.push(rel);
			}
		}
		return files;
	},


	/**
	 * Remove images that the Markdown doesn't reference
	 *
	 * MinerU saves a crop of every equation and table block next to the figures, although the
	 * Markdown has those as LaTeX and HTML. Image names are content hashes, so a file counts as
	 * referenced if its name (plain or URL-encoded) appears anywhere in the Markdown, which covers
	 * both ![](images/...) and <img src="..."> inside HTML tables.
	 */
	async _pruneImages(imagesDir, md) {
		if (!(await IOUtils.exists(imagesDir))) {
			return;
		}
		let kept = 0;
		let removed = 0;
		for (let rel of await this._listFiles(imagesDir)) {
			let name = rel.split('/').pop();
			if (md.includes(name) || md.includes(encodeURIComponent(name))) {
				kept++;
				continue;
			}
			await IOUtils.remove(PathUtils.join(imagesDir, ...rel.split('/')));
			removed++;
		}
		if (!kept) {
			await IOUtils.remove(imagesDir, { recursive: true });
		}
		Zotero.debug(`Agent Parser: Kept ${kept} referenced image(s), removed ${removed} unreferenced`);
	},


	/**
	 * If the archive wrapped everything in a single top-level directory, move its contents up
	 */
	async _hoistSingleDirectory(dir) {
		let children = await IOUtils.getChildren(dir);
		if (children.length != 1) {
			return;
		}
		let child = children[0];
		let name = PathUtils.filename(child);
		if (name == 'images' || (await IOUtils.stat(child)).type != 'directory') {
			return;
		}
		for (let path of await IOUtils.getChildren(child)) {
			await IOUtils.move(path, PathUtils.join(dir, PathUtils.filename(path)));
		}
		await IOUtils.remove(child, { recursive: true });
	}
};
