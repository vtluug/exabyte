mod game;
mod matching;

use std::net::SocketAddr;
use std::sync::{Arc, Mutex};
use std::time::Duration;

use axum::extract::ws::{Message, WebSocket, WebSocketUpgrade};
use axum::extract::State;
use axum::http::header;
use axum::response::Response;
use axum::routing::get;
use axum::Router;
use futures_util::{SinkExt, StreamExt};
use tokio::sync::mpsc;
use tower_http::services::ServeDir;

use game::Hub;

type Shared = Arc<Mutex<Hub>>;

#[tokio::main]
async fn main() {
    if let Ok(root) = std::env::var("EXABYTE_ROOT") {
        std::env::set_current_dir(&root).expect("EXABYTE_ROOT");
    }
    let count = game::load("data");
    let port: u16 = std::env::var("PORT")
        .ok()
        .and_then(|p| p.parse().ok())
        .unwrap_or(8080);
    let hub: Shared = Arc::new(Mutex::new(Hub::default()));

    let ticker = hub.clone();
    tokio::spawn(async move {
        let mut interval = tokio::time::interval(Duration::from_millis(200));
        loop {
            interval.tick().await;
            game::tick(&mut ticker.lock().unwrap());
        }
    });

    let app = Router::new()
        .route("/ws", get(upgrade))
        .route("/data/questions.json", get(questions))
        .fallback_service(ServeDir::new(".").append_index_html_on_directories(true))
        .with_state(hub);

    let addr = SocketAddr::from(([0, 0, 0, 0], port));
    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    println!("One in an Exabyte - Tech Surf: http://localhost:{port} ({count} prompts)");
    println!("LAN Party: http://localhost:{port}/party.html");
    axum::serve(listener, app).await.unwrap();
}

async fn questions() -> impl axum::response::IntoResponse {
    (
        [
            (header::CONTENT_TYPE, "application/json; charset=utf-8"),
            (header::CACHE_CONTROL, "no-cache"),
        ],
        game::payload(),
    )
}

async fn upgrade(ws: WebSocketUpgrade, State(hub): State<Shared>) -> Response {
    ws.on_upgrade(|socket| client(socket, hub))
}

async fn client(socket: WebSocket, hub: Shared) {
    static NEXT: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(1);
    let id = format!(
        "p{}",
        NEXT.fetch_add(1, std::sync::atomic::Ordering::Relaxed)
    );
    let (mut sink, mut stream) = socket.split();
    let (tx, mut rx) = mpsc::unbounded_channel::<String>();

    game::connect(&mut hub.lock().unwrap(), &id, tx);

    let writer = tokio::spawn(async move {
        while let Some(text) = rx.recv().await {
            if sink.send(Message::Text(text.into())).await.is_err() {
                break;
            }
        }
    });

    while let Some(Ok(message)) = stream.next().await {
        if let Message::Text(text) = message {
            game::handle(&mut hub.lock().unwrap(), &id, &text);
        }
    }

    game::disconnect(&mut hub.lock().unwrap(), &id);
    writer.abort();
}
