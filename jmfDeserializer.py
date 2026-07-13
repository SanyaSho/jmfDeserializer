# J.A.C.K. proprietary JMF deserializer
# Tested of JMF 112 - JMF 122
# JMFVertex struct was taken from https://twhl.info/wiki/page/Specification:_JMF

from dataclasses import dataclass
import struct

# JMF 112 - Jackhammer 1.0.155  (https://www.moddb.com/groups/jackhammer-my-favorite-level-editor/downloads/jackhammer-win32)
# JMF XXX - Jackhammer 1.0.320  (https://www.moddb.com/games/half-life/downloads/jackhammer-11320-alpha-slackware-64-bit)
# JMF 115 - Jackhammer 1.1.500  (https://www.moddb.com/groups/jackhammer-my-favorite-level-editor/downloads/jackhammer-11500-windows1)
# JMF 115 - Jackhammer 1.1.700  (https://www.moddb.com/games/gunman-chronicles/downloads/jackhammer-11700-windows)
# JMF 119 - Jackhammer 1.1.855  (https://www.moddb.com/games/gunman-chronicles/downloads/jackhammer-11855-windows)
# JMF 121 - J.A.C.K.   1.1.1064 (https://www.moddb.com/games/gunman-chronicles/downloads/jackhammer-111064-windows)
# JMF 122 - J.A.C.K.   1.1.3773 (https://www.moddb.com/games/half-life/downloads/jack-113773-windows)

class DataReader:
	def __init__( self, buf: bytes ):
		self.buf = buf
		self.off = 0

	def resetRead( self ):
		self.off = 0

	def bufAtOffset( self ):
		return self.buf[self.off:]

	def getBuf( self ):
		return self.buf

	def read( self, fmt: str ):
		s = struct.calcsize( fmt )
		v = struct.unpack_from( fmt, self.buf, self.off )
		self.off += s
		return v[0] if len(v) == 1 else v


@dataclass
class JMFString:
	length: int = 0
	string: str = None

	def __init__( self, dataReader: DataReader ):
		self.length = dataReader.read( "<i" )

		if self.length != -1: # Length can be -1 this means we need to skip reading the string data
			self.string = dataReader.read( f"<{self.length}s" ).decode( "utf-8", errors="ignore" )

	def __str__( self ):
		return self.string

@dataclass
class JMFColor:
	r: int = 0
	g: int = 0
	b: int = 0
	a: int = 0

	def __init__( self, dataReader: DataReader ):
		color = dataReader.read( ">I" )

		self.r = ( color >> 24 ) & 0xFF
		self.g = ( color >> 16 ) & 0xFF
		self.b = ( color >> 8  ) & 0xFF
		self.a = ( color >> 0  ) & 0xFF

@dataclass
class JMFVector2D:
	x: float = 0
	y: float = 0

	def __init__( self, dataReader: DataReader ):
		self.x = dataReader.read( "<f" )
		self.y = dataReader.read( "<f" )

@dataclass
class JMFVector3D:
	x: float = 0
	y: float = 0
	z: float = 0

	def __init__( self, dataReader: DataReader ):
		self.x = dataReader.read( "<f" )
		self.y = dataReader.read( "<f" )
		self.z = dataReader.read( "<f" )

@dataclass
class JMFKeyValue:
	key: JMFString = None
	value: JMFString = None

	def __init__( self, dataReader: DataReader ):
		self.key = JMFString( dataReader )
		self.value = JMFString( dataReader )

@dataclass
class JMFBackgroundImage:
	filePath: JMFString = None
	imageScale: float = 0 # double in C
	imageBrightness: int = 255 # Alpha [1-255]
	imageFiltering: int = 0 # 0 - No filtering; 1 - Linear filtering
	invertImageColors: int = 0
	imageXOffset: int = 0
	imageYOffset: int = 0
	gap: float = 0 # TODO

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.filePath = JMFString( dataReader )
		self.imageScale = dataReader.read( "<d" )
		self.imageBrightness = dataReader.read( "<I" )
		self.imageFiltering = dataReader.read( "<I" )
		self.invertImageColors = dataReader.read( "<I" )
		self.imageXOffset = dataReader.read( "<i" )
		self.imageYOffset = dataReader.read( "<i" )
		self.gap = dataReader.read( "<f" ) # TODO Something related to editor position?

@dataclass
class JMFGroup:
	groupId: int = 0
	parentGroupId: int = 0
	editorFlags: int = 0
	objectCount: int = 0
	editorColor: JMFColor = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.groupId = dataReader.read( "<i" )
		self.parentGroupId = dataReader.read( "<i" )
		self.editorFlags = dataReader.read( "<i" )
		self.objectCount = dataReader.read( "<i" )
		self.editorColor = JMFColor( dataReader )

@dataclass
class JMFVisGroup:
	groupName: JMFString = None
	groupId: int = 0
	editorColor: JMFColor = None
	isVisible: int = 0

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.groupName = JMFString( dataReader )
		self.groupId = dataReader.read( "<i" )
		self.editorColor = JMFColor( dataReader )
		self.isVisible = dataReader.read( "<c" )[0]
		# SanyaSho:
		# JMF 112 (1.0.115) wrote '80' here but the value is still written as 1 byte
		# JMF 115 (1.1.500) wrote '0' when visgroup was visible
		# JMF 115 (1.1.700) wrote '1'
		if jmfVersion > 112:
			assert 0 <= self.isVisible <= 1, "Expected to have a BOOL value" # isVisible >= 0 && isVisible <= 1

@dataclass
class JMFCamera:
	startPos: JMFVector3D = None
	endPos: JMFVector3D = None
	editorFlags: int = 0
	editorColor: JMFColor = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.startPos = JMFVector3D( dataReader )
		self.endPos = JMFVector3D( dataReader )
		self.editorFlags = dataReader.read( "<I" )
		self.editorColor = JMFColor( dataReader )

@dataclass
class JMFNode:
	nameOverride: JMFString = None
	fireEntityOnPass: JMFString = None
	origin: JMFVector3D = None
	angles: JMFVector3D = None
	editorFlags: int = 0
	editorColor: JMFColor = None
	keyValueCount: int = 0
	keyValues: list[JMFKeyValue] = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.nameOverride = JMFString( dataReader )
		self.fireEntityOnPass = JMFString( dataReader )
		self.origin = JMFVector3D( dataReader )
		self.angles = JMFVector3D( dataReader )
		self.editorFlags = dataReader.read( "<I" )
		self.editorColor = JMFColor( dataReader )
		self.keyValueCount = dataReader.read( "<I" )
		self.keyValues = []
		for i in range( 0, self.keyValueCount ):
			self.keyValues.append( JMFKeyValue( dataReader ) )

@dataclass
class JMFPath:
	classname: JMFString = None
	name: JMFString = None
	direction: int = 0 # 0 - One way; 1 - Circular; 2 - Ping-pong
	editorFlags: int = 0
	editorColor: JMFColor = None
	nodeCount: int = 0
	nodes: list[JMFNode] = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.classname = JMFString( dataReader )
		self.name = JMFString( dataReader )
		self.direction = dataReader.read( "<I" )
		self.editorFlags = dataReader.read( "<I" )
		self.editorColor = JMFColor( dataReader )
		self.nodeCount = dataReader.read( "<I" )
		self.nodes = []
		for i in range( 0, self.nodeCount ):
			self.nodes.append( JMFNode( dataReader, jmfVersion ) )

@dataclass
class JMFEntityRenderMode:
	# Normal		- 256		0b100000000				[8]
    # Color/Texture	- 262245	0b1000000000001100101	[0, 2, 5, 6, 18]
    # Glow/Additive	- 37		0b100101				[0, 2, 5]
    # Solid			- 262501	0b111101101010111001	[0, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17]
	editorRenderFlags: int = 0
	renderColor: JMFColor = None # rendercolor + renderamt
	renderMode: int = None
	renderFx: int = 0

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.editorRenderFlags = dataReader.read( "<I" )
		self.renderColor = JMFColor( dataReader )
		self.renderMode = dataReader.read( "<I" )
		self.renderFx = dataReader.read( "<I" )

@dataclass
class JMFEntityState:
	body: int = 0 # short in C
	skin: int = 0 # short in C
	sequence: int = 0
	framerate: float = 0
	scale: float = 0
	radius: float = None # Since JMF 114
	#int[7]

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		# JMF < 114 is 16 bytes (everything else is 0'd); JMF >= 114 is 48 bytes
		self.body = dataReader.read( "<H" )
		self.skin = dataReader.read( "<H" )
		self.sequence = dataReader.read( "<I" )
		self.framerate = dataReader.read( "<f" )
		self.scale = dataReader.read( "<f" )
		if jmfVersion >= 114:
			self.radius = dataReader.read( "<f" )
			dataReader.read( "<28c" ) # int[7]

@dataclass
class JMFTexDef:
	UAxis: JMFVector3D = None
	xShift: float = 0 # Texture X shift

	VAxis: JMFVector3D = None
	yShift: float = 0 # Texture Y shift

	scale: JMFVector2D = None # Texture scale

	rotate: float = 0 # Texture rotation degree

	textureAlignmentFlags: int = 0 # 1 - World-only; 3 - World + Face

	value: int = 0 # Some value used by Q2 or if game profile has 1<<4 set
	lightmapScale: int = 0 # Lightmap scale value like in Source (visible only if game profile has 1<<18 set)
	surfaceFlags: int = 0
	contentFlags: int = None # Since JMF 117

	textureName: str = None # Texture name

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		# JMF <= 117 is 124 bytes; JMF > 117 is 128 bytes
		self.UAxis = JMFVector3D( dataReader )
		self.xShift = dataReader.read( "<f" )

		self.VAxis = JMFVector3D( dataReader )
		self.yShift = dataReader.read( "<f" )

		self.scale = JMFVector2D( dataReader )

		self.rotate = dataReader.read( "<f" )

		self.textureAlignmentFlags = dataReader.read( "<I" )

		self.value = dataReader.read( "<I" )
		self.lightmapScale = dataReader.read( "<I" )
		self.surfaceFlags = dataReader.read( "<I" )
		if jmfVersion > 117: # That's where the extra 4 bytes from
			self.contentFlags = dataReader.read( "<I" )

		self.textureName = dataReader.read( "<64s" ).decode( "utf-8", errors="ignore" )

@dataclass
class JMFPlane:
	normal: JMFVector3D = None
	dist: float = None
	alignedAxis: int = 0

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.normal = JMFVector3D( dataReader )
		self.dist = dataReader.read( "<f" )
		self.alignedAxis = dataReader.read( "<I" )

@dataclass
class JMFVertex:
	coords: JMFVector3D = None
	uv: JMFVector2D = None
	selectionState: int = 0

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.coords = JMFVector3D( dataReader )
		self.uv = JMFVector2D( dataReader )
		self.selectionState = dataReader.read( "<I" )

@dataclass
class JMFFace:
	faceFlags: int = 0
	vertexCount: int = 0

	texDef: JMFTexDef = None

	plane: JMFPlane = None

	vertices: list[JMFVertex] = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.faceFlags = dataReader.read( "<I" )
		self.vertexCount = dataReader.read( "<I" )
		self.texDef = JMFTexDef( dataReader, jmfVersion )
		self.plane = JMFPlane( dataReader, jmfVersion )
		self.vertices = []
		for i in range( 0, self.vertexCount ):
			self.vertices.append( JMFVertex( dataReader, jmfVersion ) )

@dataclass
class JMFPatchData:
	position: JMFVector3D = None
	normal: JMFVector3D = None
	uv: JMFVector2D = None
	#int[1]

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.position = JMFVector3D( dataReader )
		self.normal = JMFVector3D( dataReader )
		self.uv = JMFVector2D( dataReader )
		dataReader.read( "<I" )

@dataclass
class JMFPatch:
	numColumns: int = 0
	numRows: int = 0

	texDef: JMFTexDef = None

	editorFlags: int = 0

	patchData: list[list[JMFPatchData]] = 0

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.numColumns = dataReader.read( "<I" )
		self.numRows = dataReader.read( "<I" )

		self.texDef = JMFTexDef( dataReader, jmfVersion )

		self.editorFlags = dataReader.read( "<I" )

		self.patchData = []
		for i in range( 0, 32 ):
			row = []
			for j in range( 0, 32 ):
				row.append( JMFPatchData( dataReader, jmfVersion ) )
			self.patchData.append( row )

@dataclass
class JMFOverlayData:
	position: JMFVector3D = None
	uv: JMFVector2D = None
	#int[1]

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.position = JMFVector3D( dataReader )
		self.uv = JMFVector2D( dataReader )
		dataReader.read( "<I" )

@dataclass
class JMFOverlay:
	texDef: JMFTexDef = None

	editorFlags: int = 0

	plane: JMFPlane = None

	overlayData: list[JMFOverlayData] = 0

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.texDef = JMFTexDef( dataReader, jmfVersion )

		self.editorFlags = dataReader.read( "<I" )

		self.plane = JMFPlane( dataReader, jmfVersion )

		self.overlayData = []
		for i in range( 0, 4 ):
			self.overlayData.append( JMFOverlayData( dataReader, jmfVersion ) )

@dataclass
class JMFBrush:
	patchCount: int = 0

	editorFlags: int = 0
	groupId: int = 0
	parentGroupId: int = 0
	editorColor: JMFColor = None

	visGroupCount: int = 0
	visGroups: list[int] = None

	faceCount: int = 0
	faces: list[JMFFace] = None

	patch: JMFPatch = None
	overlay: JMFOverlay = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.patchCount = dataReader.read( "<I" )

		self.editorFlags = dataReader.read( "<I" )
		self.groupId = dataReader.read( "<I" )
		self.parentGroupId = dataReader.read( "<I" )
		self.editorColor = JMFColor( dataReader )

		self.visGroupCount = dataReader.read( "<I" )
		self.visGroups = []
		for i in range( 0, self.visGroupCount ):
			self.visGroups.append( dataReader.read( "<I" ) )

		self.faceCount = dataReader.read( "<I" )
		self.faces = []
		for i in range( 0, self.faceCount ):
			self.faces.append( JMFFace( dataReader, jmfVersion ) )

		if self.patchCount == 1:
			self.patch = JMFPatch( dataReader, jmfVersion )

		if self.patchCount == 2:
			self.overlay = JMFOverlay( dataReader, jmfVersion )

@dataclass
class JMFEntity:
	classname: JMFString = None
	origin: JMFVector3D = None
	editorFlags: int = 0
	groupId: int = 0
	parentGroupId: int = 0
	editorColor: JMFColor = None

	# Possible keys:
	# "spawnflags"
	# "origin"			# JMF >= 113
	# "angles"			# JMF >= 113
	# "scale"			# JMF >= 113
	# "targetname"		# JMF >= 116
	# "target"			# JMF >= 116
	# "skyname"			# JMF >= 117
	# "model"			# JMF >= 119
	# "model"			# JMF >= 119
	# "texture"			# JMF >= 119
	# "model"			# JMF >= 119
	# "model"			# JMF >= 119
	# "script"			# JMF >= 121
	keys: list[JMFString] = None

	spawnflags: int = 0
	angles: JMFVector3D = None

	renderMode: JMFEntityRenderMode = None

	entityState: JMFEntityState = None

	keyValueCount: int = 0
	keyValues: list[JMFKeyValue] = None

	visGroupCount: int = 0
	visGroups: list[int] = None

	brushCount: int = 0
	brushes: list[JMFBrush] = None

	def __init__( self, dataReader: DataReader, jmfVersion: int ):
		self.classname = JMFString( dataReader )
		self.origin = JMFVector3D( dataReader )
		self.editorFlags = dataReader.read( "<I" )
		self.groupId = dataReader.read( "<I" )
		self.parentGroupId = dataReader.read( "<I" )
		self.editorColor = JMFColor( dataReader )

		self.keys = []
		self.keys.append( JMFString( dataReader ) )		# "spawnflags"
		expectedKeys = 1
		if jmfVersion >= 113:
			self.keys.append( JMFString( dataReader ) )	# "origin"
			self.keys.append( JMFString( dataReader ) )	# "angles"
			# askForVersion113BugWorkaround
			self.keys.append( JMFString( dataReader ) )	# "scale"
			expectedKeys += 3
		if jmfVersion >= 116:
			self.keys.append( JMFString( dataReader ) )	# "targetname"
			self.keys.append( JMFString( dataReader ) )	# "target"
			expectedKeys += 2
		if jmfVersion >= 117:
			self.keys.append( JMFString( dataReader ) )	# "skyname"
			expectedKeys += 1
		if jmfVersion >= 119:
			self.keys.append( JMFString( dataReader ) )	# "model"
			self.keys.append( JMFString( dataReader ) )	# "model"
			self.keys.append( JMFString( dataReader ) )	# "texture"
			self.keys.append( JMFString( dataReader ) )	# "model"
			self.keys.append( JMFString( dataReader ) )	# "model"
			expectedKeys += 5
		if jmfVersion >= 121:
			self.keys.append( JMFString( dataReader ) )	# "script"
			expectedKeys += 1

		# Validate the JMF, if you hit this then you probably have a broken JMF 113
		assert len( self.keys ) == expectedKeys, f"JMF {jmfVersion}: expected {expectedKeys} keys, got {len(self.keys)}"

		self.spawnflags = dataReader.read( "<I" )
		self.angles = JMFVector3D( dataReader )

		# Entity RenderMode
		self.renderMode = JMFEntityRenderMode( dataReader, jmfVersion )

		# Entity Params
		self.entityState = JMFEntityState( dataReader, jmfVersion )

		self.keyValueCount = dataReader.read( "<I" )
		assert self.keyValueCount < 32000, "Reached maximum KeyValue limit (32000)"

		self.keyValues = []
		for i in range( 0, self.keyValueCount ):
			self.keyValues.append( JMFKeyValue( dataReader ) )

		self.visGroupCount = dataReader.read( "<I" )
		self.visGroups = []
		for i in range( 0, self.visGroupCount ):
			self.visGroups.append( dataReader.read( "<I" ) )

		self.brushCount = dataReader.read( "<I" )
		self.brushes = []
		for i in range( 0, self.brushCount ):
			self.brushes.append( JMFBrush( dataReader, jmfVersion ) )

@dataclass
class JMFHeader:
	magic: int = 0
	version: int = 0

	hasExportPath: int = 0 # Was the map ever exported?
	exportPath: JMFString = None # Map export path

	backgroundImages: list[JMFBackgroundImage] = None # List of background images (NOTE: There's always 3 of them even if they were never set)

	groupCount: int = 0
	groups: list[JMFGroup] = None

	visGroupCount: int = 0
	visGroups: list[JMFVisGroup] = None

	cordonBoxMin: JMFVector3D = None
	cordonBoxMax: JMFVector3D = None

	cameraCount: int = 0
	cameras: list[JMFCamera] = None

	pathCount: int = 0
	paths: list[JMFPath] = None

	entities: list[JMFEntity] = None

if __name__ == "__main__":
	with open( "mapsrc.jmf", "rb" ) as f:
		dataReader = DataReader( f.read() )

	jmfHeader = JMFHeader()

	# Magic
	jmfHeader.magic = dataReader.read( "<I" )
	assert jmfHeader.magic == 0x464D484A, f"Wrong header magic {hex( jmfHeader.magic )}" # LE JHMF

	# Version
	jmfHeader.version = dataReader.read( "<I" )
	assert 110 <= jmfHeader.version <= 122, f"Version {jmfHeader.version} is not supported!" # ver >= 110 && ver <= 122

	# Export path (Since JMF114)
	if jmfHeader.version >= 114:
		jmfHeader.hasExportPath = dataReader.read( "<I" )
		assert 0 <= jmfHeader.hasExportPath <= 1, "Expected to have a BOOL value" # b >= 0 && b <= 1

		if jmfHeader.hasExportPath != 0:
			jmfHeader.exportPath = JMFString( dataReader )

	# Background images (Since JMF122)
	if jmfHeader.version >= 122:
		jmfHeader.backgroundImages = []
		for i in range( 0, 3 ):
			jmfHeader.backgroundImages.append( JMFBackgroundImage( dataReader, jmfHeader.version ) )

	# Brush/Entity groups
	jmfHeader.groupCount = dataReader.read( "<I" )
	jmfHeader.groups = []
	for i in range( 0, jmfHeader.groupCount ):
		jmfHeader.groups.append( JMFGroup( dataReader, jmfHeader.version ) )

	# Vis groups
	jmfHeader.visGroupCount = dataReader.read( "<I" )
	jmfHeader.visGroups = []
	for i in range( 0, jmfHeader.visGroupCount ):
		jmfHeader.visGroups.append( JMFVisGroup( dataReader, jmfHeader.version ) )

	# Cordon box
	jmfHeader.cordonBoxMin = JMFVector3D( dataReader )
	jmfHeader.cordonBoxMax = JMFVector3D( dataReader )

	# Cameras
	jmfHeader.cameraCount = dataReader.read( "<I" )
	jmfHeader.cameras = []
	for i in range( 0, jmfHeader.cameraCount ):
		jmfHeader.cameras.append( JMFCamera( dataReader, jmfHeader.version ) )

	# Path Nodes
	jmfHeader.pathCount = dataReader.read( "<I" )
	jmfHeader.paths = []
	for i in range( 0, jmfHeader.pathCount ):
		jmfHeader.paths.append( JMFPath( dataReader, jmfHeader.version ) )

	# Entities
	jmfHeader.entities = []
	while dataReader.bufAtOffset(): # Read until EOF
		jmfHeader.entities.append( JMFEntity( dataReader, jmfHeader.version ) )

	print( jmfHeader )

	for ent in jmfHeader.entities:
		print( ent )
