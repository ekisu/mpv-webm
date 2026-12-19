class WebP extends Format
	new: =>
		@displayName = "WebP"
		@supportsTwopass = false
		@videoCodec = "libwebp"
		@audioCodec = ""
		@outputExtension = "webp"
		@acceptsBitrate = false

	getFlags: =>
		quality = math.max(0, math.min(100, 100 - (options.crf * 2.5)))
		
		{
			"--ovcopts-add=threads=#{options.threads}",
			"--ovcopts-add=compression_level=6",
			"--ovcopts-add=quality=#{quality}",
			"--ofopts-add=loop=0"
		}

	postCommandModifier: (command, region, times) =>
		new_command = {}
		for _, v in ipairs command
			if not v\match("^%-%-ovcopts%-add=crf=")
				append(new_command, {v})
		return new_command

formats["webp"] = WebP!
