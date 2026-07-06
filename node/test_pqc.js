const tls = require('tls');

const host = 'web03.uih.co.th';
const port = 443;

function testConnection(curves) {
    return new Promise((resolve) => {
        const options = {
            host: host,
            port: port,
            servername: host,
            rejectUnauthorized: false
        };

        if (curves) {
            options.ecdhCurve = curves;
        }

        const socket = tls.connect(options, () => {
            const cipher = socket.getCipher();
            console.log(`\n[SUCCESS] Connected to ${host} using curves: "${curves || 'Default'}"`);
            console.log(`Protocol: ${socket.getProtocol()}`);
            console.log(`Cipher: ${cipher.name} (${cipher.version})`);
            socket.end();
            resolve(true);
        });

        socket.on('error', (err) => {
            console.log(`\n[FAILED] Connected to ${host} using curves: "${curves || 'Default'}"`);
            console.log(`Reason: ${err.message}`);
            resolve(false);
        });
    });
}

async function run() {
    console.log(`Testing TLS connection to https://${host}`);
    
    // ทดสอบแบบ Default
    await testConnection(null);

    // ทดสอบแบบระบุ ML-KEM (Pure PQC)
    await testConnection('mlkem768');
}

run().catch(console.error);
